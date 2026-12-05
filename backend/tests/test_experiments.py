from app.routers.experiments import summarize
def test_summary():
    assert summarize([1,2,3])=={"samples":3,"mean_ms":2.0,"p95_ms":3,"max_ms":3}
