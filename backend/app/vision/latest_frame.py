from threading import Lock
from time import monotonic
class LatestFrame:
    def __init__(self):
        self.lock=Lock()
        self.value=None
        self.sequence=0
    def publish(self,frame):
        with self.lock:
            self.sequence+=1
            self.value=(self.sequence,monotonic(),frame.copy())
            return self.sequence
    def read(self,after=0):
        with self.lock:
            if self.value is None or self.value[0]<=after:
                return None
            seq,ts,frame=self.value
            return seq,ts,frame.copy()
    def clear(self):
        with self.lock:
            self.value=None
