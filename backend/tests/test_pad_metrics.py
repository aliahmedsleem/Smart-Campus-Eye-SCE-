import pytest
from app.vision.pad_metrics import evaluate

def test_metrics():
    r=evaluate([("bona_fide","",.9),("bona_fide","",.2),("attack","print",.8),("attack","print",.1),("attack","screen",.1)],.5)
    assert r["bpcer"]==.5
    assert r["attack_types"]["print"]["apcer"]==.5
    assert r["attack_types"]["screen"]["apcer"]==0
    assert r["worst_apcer"]==.5
    assert r["pooled_apcer"]==pytest.approx(1/3)
def test_invalid():
    with pytest.raises(ValueError):evaluate([("attack","print",.1)],.5)
    with pytest.raises(ValueError):evaluate([("bona_fide","",float("nan"))],.5)
def test_threshold_boundary():
    r=evaluate([("bona_fide","",.5),("attack","screen",.5)],.5)
    assert r["bpcer"]==0 and r["worst_apcer"]==1
