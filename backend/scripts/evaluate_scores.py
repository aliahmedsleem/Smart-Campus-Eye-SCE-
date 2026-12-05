import argparse
import csv
import json
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app.vision.evaluation import evaluate,sweep

def main():
    p=argparse.ArgumentParser(description="Evaluate offline, consented benchmark similarity scores")
    p.add_argument("scores",type=Path)
    p.add_argument("--threshold",type=float,required=True)
    p.add_argument("--output",type=Path,required=True)
    args=p.parse_args()
    groups={"genuine":[],"impostor":[]}
    with args.scores.open(encoding="utf-8-sig",newline="") as f:
        for row in csv.DictReader(f):
            groups[row["label"]].append(float(row["score"]))
    report={"fixed_threshold":evaluate(**groups,threshold=args.threshold),"exploratory_curve":sweep(**groups)}
    args.output.write_text(json.dumps(report,indent=2,allow_nan=False),encoding="utf-8")
    print(json.dumps(report["fixed_threshold"],indent=2))
if __name__=="__main__":
    main()
