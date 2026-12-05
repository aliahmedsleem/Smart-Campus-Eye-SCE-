from threading import Lock
from time import monotonic
class RateLimit:
    def __init__(self,limit=10,window=60,capacity=4096,clock=monotonic):
        self.limit=limit
        self.window=window
        self.capacity=capacity
        self.clock=clock
        self.buckets={}
        self.lock=Lock()
    def allow(self,key):
        with self.lock:
            now=self.clock()
            if key not in self.buckets or self.buckets[key][0]<=now:
                self.buckets={k:v for k,v in self.buckets.items() if v[0]>now}
                if len(self.buckets)>=self.capacity:
                    return False
                self.buckets[key]=(now+self.window,0)
            end,count=self.buckets[key]
            if count>=self.limit:
                return False
            self.buckets[key]=(end,count+1)
            return True
login_limit=RateLimit()
