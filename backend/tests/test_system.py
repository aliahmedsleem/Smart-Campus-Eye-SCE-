from fastapi.testclient import TestClient
from app.main import app
from app.auth import current_user
from types import SimpleNamespace
def test_diagnostics_permissions():
    client=TestClient(app)
    assert client.get("/api/system/diagnostics").status_code==401
    app.dependency_overrides[current_user]=lambda:SimpleNamespace(role="security")
    try:
        assert client.get("/api/system/diagnostics").status_code==403
    finally:
        app.dependency_overrides.pop(current_user,None)
