import base64
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.main import app
from app.database import Base,get_db
from app.auth import current_user
from app.models import Student,User,StudentCredential
from app.routers import credentials

def test_credential_lifecycle(monkeypatch):
    engine=create_engine("sqlite://",connect_args={"check_same_thread":False},poolclass=StaticPool)
    Base.metadata.create_all(engine)
    factory=sessionmaker(bind=engine,expire_on_commit=False)
    with factory() as db:
        student=Student(student_number="QA1",full_name="Synthetic Student",department="IT",year=1)
        user=User(username="qa",password_hash="unused",role="admin")
        db.add_all([student,user])
        db.commit()
    def override():
        with factory() as db:
            yield db
    app.dependency_overrides[get_db]=override
    app.dependency_overrides[current_user]=lambda:user
    tokens=iter(["A"*43,"B"*43])
    monkeypatch.setattr(credentials.secrets,"token_urlsafe",lambda n:next(tokens))
    client=TestClient(app)
    try:
        path=f"/api/credentials/{student.id}"
        def resolve(value):
            return client.post("/api/credentials/resolve",json={"token":"SCE1:"+value*43})
        first=client.post(path+"/issue")
        assert first.status_code==200
        assert base64.b64decode(first.json()["qr_png"]).startswith(b"\x89PNG")
        assert resolve("A").status_code==200
        with factory() as db:
            assert db.get(StudentCredential,student.id).digest==credentials.digest("SCE1:"+"A"*43)
        assert client.post(path+"/issue").status_code==200
        assert resolve("A").status_code==404
        assert resolve("B").status_code==200
        assert client.post(path+"/revoke").status_code==200
        assert resolve("B").status_code==404
        user.role="security"
        assert client.post(path+"/issue").status_code==403
    finally:
        app.dependency_overrides.clear()
        engine.dispose()
