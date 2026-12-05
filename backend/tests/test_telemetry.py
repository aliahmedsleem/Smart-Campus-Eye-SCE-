from app.vision.telemetry import TimingWindow
def test_bounded_window():
    w=TimingWindow(3)
    assert w.summary()["mean_ms"] is None
    for x in [100,10,20,30]:
        w.record(x)
    assert w.summary()["samples"]==3
    assert w.summary()["mean_ms"]==20
    assert w.summary()["p95_ms"]==30
