from app.vision.diagnostics import inspect_models, NAMES

def test_missing_models(tmp_path):
    result = inspect_models(tmp_path)
    assert result["status"] == "not_configured"
    assert not result["access_enabled"]
    assert not any(result["models"].values())

def test_partial_models(tmp_path):
    (tmp_path / NAMES[0]).touch()
    result = inspect_models(tmp_path)
    assert result["status"] == "not_configured"
    assert sum(result["models"].values()) == 1
