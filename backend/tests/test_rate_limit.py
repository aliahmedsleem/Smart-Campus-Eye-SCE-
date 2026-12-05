from app.rate_limit import RateLimit
def test_limit_and_expiry():
    clock=[0]
    r=RateLimit(limit=2,window=60,capacity=2,clock=lambda:clock[0])
    assert r.allow("a") and r.allow("a")
    assert not r.allow("a")
    assert r.allow("b")
    assert not r.allow("c")
    clock[0]=60
    assert r.allow("a") and r.allow("c")
