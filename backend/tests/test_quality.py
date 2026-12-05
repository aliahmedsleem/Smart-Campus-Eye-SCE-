from app.vision.quality import quality_issues
def test_good_quality():
    assert quality_issues(80,40,35,12,False)==[]
def test_multiple_issues():
    assert len(quality_issues(79,39,34,11,True))==5
def test_overexposure():
    assert quality_issues(100,50,221,20,False)==["Reduce lighting"]
