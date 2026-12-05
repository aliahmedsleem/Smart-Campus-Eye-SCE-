import argparse,csv,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app.vision.pad_metrics import evaluate

def main():
    p=argparse.ArgumentParser(description="Evaluate externally obtained PAD scores; higher means bona fide")
    p.add_argument("csv",type=Path)
    p.add_argument("--threshold",type=float,required=True)
    p.add_argument("--output",type=Path)
    a=p.parse_args()
    with a.csv.open(encoding="utf-8-sig",newline="") as f:
        rows=[(r["label"],r["attack_type"],float(r["score"])) for r in csv.DictReader(f)]
    report=json.dumps(evaluate(rows,a.threshold),indent=2)
    if a.output:
        with a.output.open("x",encoding="utf-8") as f:f.write(report+"\n")
    print(report)
if __name__=="__main__":main()
