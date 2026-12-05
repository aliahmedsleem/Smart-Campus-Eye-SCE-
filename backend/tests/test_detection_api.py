from fastapi.testclient import TestClient
from app.main import app
from app.auth import current_user

def test_detection_requires_auth():
    assert TestClient(app).post("/api/ai/detect",content=b"x").status_code==401

def test_detection_validation():
    app.dependency_overrides[current_user]=lambda: object()
    try:
        client=TestClient(app)
        assert client.post("/api/ai/detect",content=b"x").status_code==415
        assert client.post("/api/ai/detect",content=b"x",headers={"Content-Type":"image/jpeg"}).status_code==422
        assert client.post("/api/ai/detect",content=b"x"*1000001,headers={"Content-Type":"image/jpeg"}).status_code==413
    finally:
        app.dependency_overrides.pop(current_user,None)
