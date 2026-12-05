import argparse,json,sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app.vision.detection import Detector
from app.vision.diagnostics import WEIGHTS,NAMES
from app.vision.telemetry import TimingWindow
def main():
    import numpy as np
    p=argparse.ArgumentParser()
    p.add_argument("--iterations",type=int,default=100)
    args=p.parse_args()
    if not 1<=args.iterations<=10000:
        p.error("iterations must be 1..10000")
    detector=Detector(WEIGHTS/NAMES[0])
    frame=np.zeros((720,1280,3),dtype=np.uint8)
    for _ in range(5):
        detector.analyze(frame)
    window=TimingWindow(args.iterations)
    start=time.perf_counter()
    for _ in range(args.iterations):
        t=time.perf_counter()
        detector.analyze(frame)
        window.record((time.perf_counter()-t)*1000)
    print(json.dumps({**window.summary(),"fps":args.iterations/(time.perf_counter()-start),"input":"synthetic blank 1280x720; no camera or network"},indent=2))
if __name__=="__main__":
    main()
