"""Face localization and image quality only; no identity inference."""
from threading import Lock
from time import perf_counter
from pathlib import Path
from .quality import quality_issues

class Detector:
    def __init__(self, model):
        import cv2
        self.cv = cv2
        self.net = cv2.FaceDetectorYN.create(str(Path(model)), "", (320,320), .9,.3,5000)
        self.lock = Lock()

    def analyze(self, image):
        cv = self.cv
        h,w = image.shape[:2]
        if min(h,w)<32 or max(h,w)>1920:
            raise ValueError("Unsupported dimensions")
        start=perf_counter()
        scale=min(1,640/max(h,w))
        sw,sh=max(1,round(w*scale)),max(1,round(h*scale))
        resized=cv.resize(image,(sw,sh)) if scale<1 else image
        with self.lock:
            self.net.setInputSize((sw,sh))
            _,faces=self.net.detect(resized)
        results=[]
        for face in ([] if faces is None else faces):
            x,y,bw,bh=map(float,face[:4])
            left=max(0,min(w,int(x*w/sw)))
            top=max(0,min(h,int(y*h/sh)))
            right=max(0,min(w,int((x+bw)*w/sw)))
            bottom=max(0,min(h,int((y+bh)*h/sh)))
            if right<=left or bottom<=top:
                continue
            gray=cv.cvtColor(image[top:bottom,left:right],cv.COLOR_BGR2GRAY)
            blur=float(cv.Laplacian(gray,cv.CV_64F).var())
            exposure=float(gray.mean())
            contrast=float(gray.std())
            clipped=x<0 or y<0 or x+bw>sw or y+bh>sh
            issues=quality_issues(min(right-left,bottom-top),blur,exposure,contrast,clipped)
            results.append({"box":[left/w,top/h,(right-left)/w,(bottom-top)/h],"confidence":float(face[-1]),"sharpness":blur,"brightness":exposure,"contrast":contrast,"quality_issues":issues,"quality_ok":not issues})
        return {"faces":results,"inference_ms":round((perf_counter()-start)*1000,2)}
