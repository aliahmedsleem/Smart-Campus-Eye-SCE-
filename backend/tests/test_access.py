from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.main import app
from app.database import Base,get_db
from app.auth import current_user
from app.models import Student,User

def test_manual_access():
    engine=create_engine("sqlite://",connect_args={"check_same_thread":False},poolclass=StaticPool)
    Base.metadata.create_all(engine)
    factory=sessionmaker(bind=engine,expire_on_commit=False)
    with factory() as db:
        user=User(username="operator",password_hash="unused",role="security")
        db.add_all([user,Student(student_number="S1",full_name="Test",department="IT",year=1),Student(student_number="S2",full_name="Inactive",department="IT",year=1,active=False)])
        db.commit()
    client=TestClient(app)
    assert client.get("/api/access/events").status_code==401
    def override():
        with factory() as db:
            yield db
    app.dependency_overrides[get_db]=override
    app.dependency_overrides[current_user]=lambda:user
    try:
        data={"student_number":"S1","direction":"entry","confirmed":True}
        assert client.post("/api/access/events",json={**data,"confirmed":False}).status_code==422
        assert client.post("/api/access/events",json={**data,"student_number":"S2"}).status_code==409
        assert client.post("/api/access/events",json={**data,"student_number":"missing"}).status_code==404
        response=client.post("/api/access/events",json=data)
        assert response.status_code==201
        assert response.json()["method"]=="manual_confirmation"
        assert len(client.get("/api/access/events").json())==1
    finally:
        app.dependency_overrides.clear()
        engine.dispose()
