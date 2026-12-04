from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    result = client.get("/api/health")
    assert result.status_code == 200
    assert result.json()["status"] == "ok"

def test_dashboard_empty_state_is_honest():
    result = client.get("/api/dashboard/summary")
    assert result.status_code == 200
    data = result.json()
    assert data["live_data"] is False
    assert data["enrolled_students"] == 0

def test_unknown_endpoint():
    assert client.get("/api/not-an-endpoint").status_code == 404
