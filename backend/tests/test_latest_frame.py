from app.vision.latest_frame import LatestFrame
def test_latest_only():
    b=LatestFrame()
    assert b.read() is None
    f=[1]
    b.publish(f)
    f[0]=9
    assert b.read()[2]==[1]
    seq=b.publish([2])
    assert b.read()[2]==[2]
    assert b.read(after=seq) is None
    b.clear()
    assert b.read() is None
