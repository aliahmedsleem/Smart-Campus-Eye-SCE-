import pytest
from app.vision.metrics import cosine_similarity, error_rates

def test_cosine():
    assert cosine_similarity([1,2],[2,4]) == pytest.approx(1)
    assert cosine_similarity([1,0],[0,1]) == 0
    assert cosine_similarity([1,0],[-1,0]) == -1

@pytest.mark.parametrize("a,b", [([],[]),([0],[1]),([1],[1,2]),([float("nan")],[1])])
def test_invalid(a,b):
    with pytest.raises(ValueError):
        cosine_similarity(a,b)

def test_rates():
    assert error_rates([.9,.4],[.2,.6],.5) == {"far":.5,"frr":.5,"genuine_count":2,"impostor_count":2}

def test_invalid_rates():
    with pytest.raises(ValueError):
        error_rates([], [.2], .5)
