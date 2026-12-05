from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.main import app
from app.database import Base,get_db
from app.models import User
from app.auth import hasher

def test_auth_and_student_permissions():
    engine=create_engine("sqlite://",connect_args={"check_same_thread":False},poolclass=StaticPool)
    Base.metadata.create_all(engine)
    factory=sessionmaker(bind=engine,expire_on_commit=False)
    with factory() as db:
        db.add_all([User(username="admin",password_hash=hasher.hash("test-password-123"),role="admin"),User(username="guard",password_hash=hasher.hash("test-password-123"),role="security")])
        db.commit()
    def override():
        with factory() as db:
            yield db
    app.dependency_overrides[get_db]=override
    try:
        client=TestClient(app)
        assert client.get("/api/students").status_code==401
        def login(username):
            response=client.post("/api/auth/login",json={"username":username,"password":"test-password-123"})
            assert response.status_code==200
            return {"Authorization":"Bearer "+response.json()["access_token"]}
        admin=login("admin")
        guard=login("guard")
        data={"student_number":"S001","full_name":"Test Student","department":"Engineering","year":1}
        assert client.post("/api/students",json=data,headers=guard).status_code==403
        assert client.post("/api/students",json=data,headers=admin).status_code==201
        assert client.post("/api/students",json=data,headers=admin).status_code==409
        assert len(client.get("/api/students",headers=guard).json())==1
        assert client.post("/api/auth/logout",headers=admin).status_code==200
        assert client.get("/api/auth/me",headers=admin).status_code==401
    finally:
        app.dependency_overrides.clear()
        engine.dispose()
