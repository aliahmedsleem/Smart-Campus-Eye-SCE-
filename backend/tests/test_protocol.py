import pytest
from app.vision.protocol import validate
def rows():
    return [dict(sample_id=str(i),participant_id=s,session_id=s,split=s,label=l) for i,(s,l) in enumerate((s,l) for s in ("development","test") for l in ("bona_fide","attack"))]
def test_valid():
    assert validate(rows())["samples"]==4
def test_leakage():
    r=rows()
    r[2]["participant_id"]="development"
    with pytest.raises(ValueError,match="Participant leakage"):validate(r)
def test_duplicate():
    r=rows()
    r[1]["sample_id"]=r[0]["sample_id"]
    with pytest.raises(ValueError,match="Duplicate"):validate(r)
