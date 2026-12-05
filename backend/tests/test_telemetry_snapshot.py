from app.vision.telemetry import TimingWindow
def test_snapshot_order_and_isolation():
    w=TimingWindow(2)
    for v in (3,1,2):w.record(v)
    s=w.snapshot()
    assert s==[1,2]
    s.clear()
    assert w.snapshot()==[1,2]
