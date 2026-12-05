"""Offline verification of two consented images; no storage or access decisions."""
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import cv2
from app.vision.engine import FaceEngine, FaceQualityError

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("detector","recognizer","reference","probe"):
        p.add_argument("--"+name,required=True)
    p.add_argument("--consent",action="store_true",required=True)
    a=p.parse_args()
    try:
        engine=FaceEngine(a.detector,a.recognizer)
        images=[cv2.imread(x) for x in (a.reference,a.probe)]
        print(json.dumps(engine.compare(*images),indent=2))
    except (FaceQualityError,FileNotFoundError,cv2.error) as exc:
        p.exit(2,f"Verification unavailable: {exc}\n")
if __name__=="__main__":
    main()
