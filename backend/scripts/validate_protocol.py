import argparse,csv,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app.vision.protocol import validate
def main():
    p=argparse.ArgumentParser()
    p.add_argument("manifest",type=Path)
    a=p.parse_args()
    with a.manifest.open(encoding="utf-8-sig",newline="") as f:
        print(json.dumps(validate(csv.DictReader(f)),indent=2))
if __name__=="__main__":main()
