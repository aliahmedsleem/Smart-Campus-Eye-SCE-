from fastapi.testclient import TestClient
from app.main import app
client=TestClient(app)
def test_health():
    assert client.get("/api/health").json()["status"]=="ok"
def test_dashboard_requires_auth():
    assert client.get("/api/dashboard/summary").status_code==401
def test_unknown_endpoint():
    assert client.get("/api/not-an-endpoint").status_code==404
