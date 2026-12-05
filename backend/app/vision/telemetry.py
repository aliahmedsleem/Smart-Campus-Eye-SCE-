from collections import deque
from threading import Lock
from math import ceil,isfinite
class TimingWindow:
    def __init__(self,size=256):
        self.values=deque(maxlen=size)
        self.lock=Lock()
    def record(self,ms):
        if not isfinite(ms) or ms<0:
            raise ValueError("Invalid timing")
        with self.lock:
            self.values.append(ms)
    def snapshot(self):
        with self.lock:
            return list(self.values)
    def summary(self):
        values=sorted(self.snapshot())
        n=len(values)
        return {"samples":n,"mean_ms":round(sum(values)/n,2) if n else None,"p95_ms":round(values[ceil(n*.95)-1],2) if n else None,"scope":"recent successful requests in this process"}
timings=TimingWindow()
