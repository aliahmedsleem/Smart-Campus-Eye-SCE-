import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine,select,func
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.main import app
from app.database import Base,get_db
from app.auth import current_user
from app.models import User,Student,Enrollment,AccessEvent
from datetime import datetime

@pytest.fixture
def context():
    engine=create_engine("sqlite://",connect_args={"check_same_thread":False},poolclass=StaticPool)
    Base.metadata.create_all(engine)
    factory=sessionmaker(bind=engine,expire_on_commit=False)
    with factory() as db:
        actor=User(username="admin-test",password_hash="unused",role="admin")
        db.add(actor);db.flush()
        photo=Enrollment(photo=b"test-fixture",operator_id=actor.id,created_at=datetime(2025,1,1))
        db.add(photo);db.commit()
    def override():
        with factory() as db:yield db
    app.dependency_overrides[get_db]=override
    app.dependency_overrides[current_user]=lambda:actor
    try:yield TestClient(app),factory,actor,photo.id
    finally:
        app.dependency_overrides.clear();engine.dispose()

def create(client,direction="entry"):
    response=client.post("/api/access/pending",json={"direction":direction,"confirmed":True})
    assert response.status_code==201
    return response.json()["id"]

def test_registration_and_existing_link(context):
    client,factory,actor,photo=context
    mid=create(client)
    original=client.get("/api/access/pending").json()[0]["created_at"]
    payload={"student_number":"S1","full_name":"Test Student","department":"IT","year":1,"enrollment_id":photo}
    response=client.post(f"/api/access/pending/{mid}/register",json=payload)
    assert response.status_code==200,response.text
    sid=response.json()["student_id"]
    assert client.get("/api/access/pending").json()==[]
    assert client.post(f"/api/access/pending/{mid}/register",json=payload).status_code==409
    profile=client.get(f"/api/students/{sid}/profile").json()
    assert profile["photo"] is not None
    assert profile["events"][0]["created_at"]==original
    mid2=create(client,"exit")
    assert client.post(f"/api/access/pending/{mid2}/link",json={"student_number":"S1","confirmed":True}).status_code==200
    assert client.post(f"/api/access/pending/{mid2}/link",json={"student_number":"S1","confirmed":True}).status_code==409
    with factory() as db:
        assert db.scalar(select(func.count()).select_from(Student))==1
        assert db.scalar(select(func.count()).select_from(AccessEvent))==2

def test_invalid_photo_rolls_back_and_security_cannot_register(context):
    client,factory,actor,photo=context
    mid=create(client)
    payload={"student_number":"S2","full_name":"Test","department":"IT","year":1,"enrollment_id":99999}
    assert client.post(f"/api/access/pending/{mid}/register",json=payload).status_code==409
    assert len(client.get("/api/access/pending").json())==1
    with factory() as db:
        assert db.scalar(select(func.count()).select_from(Student))==0
        assert db.scalar(select(func.count()).select_from(AccessEvent))==0
    actor.role="security"
    assert client.post(f"/api/access/pending/{mid}/register",json=payload).status_code==403
    assert client.get("/api/students/1/profile").status_code==403
