import pytest
from app.vision.evaluation import evaluate,sweep

def test_separated():
    assert sweep([.8,.9],[.1,.2])["approximate_eer"]==0
def test_threshold_ties():
    r=evaluate([.5,.4],[.5,.2],.5)
    assert r["far"]==.5 and r["frr"]==.5
def test_invalid():
    for scores in ([],[float("nan")],[1.1]):
        with pytest.raises(ValueError):
            sweep(scores,[.1])
def test_overlap():
    assert sweep([.5],[.5])["approximate_eer"]==.5
