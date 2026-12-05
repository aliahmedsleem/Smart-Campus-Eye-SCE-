"""Local, consent-based single-face verification research engine."""
from pathlib import Path
from threading import Lock
import cv2
import numpy as np
from .metrics import cosine_similarity

class FaceQualityError(ValueError):
    pass

class FaceEngine:
    def __init__(self, detector_path, recognizer_path):
        for path in (detector_path, recognizer_path):
            if not Path(path).is_file():
                raise FileNotFoundError(path)
        self.detector = cv2.FaceDetectorYN.create(str(detector_path), "", (320,320), 0.9, 0.3, 5000)
        self.recognizer = cv2.FaceRecognizerSF.create(str(recognizer_path), "")
        self.lock = Lock()

    def embedding(self, image):
        if not isinstance(image, np.ndarray) or image.dtype != np.uint8 or image.ndim != 3 or image.shape[2] != 3:
            raise FaceQualityError("Expected uint8 BGR image")
        h,w = image.shape[:2]
        if min(h,w)<112 or max(h,w)>4096:
            raise FaceQualityError("Unsupported image dimensions")
        with self.lock:
            self.detector.setInputSize((w,h))
            _, faces = self.detector.detect(image)
            if faces is None or len(faces)!=1:
                raise FaceQualityError("Exactly one face required")
            face = faces[0]
            x,y,bw,bh = map(float,face[:4])
            if min(bw,bh)<80 or x<0 or y<0 or x+bw>w or y+bh>h:
                raise FaceQualityError("Face too small or clipped")
            aligned = self.recognizer.alignCrop(image,face)
            gray = cv2.cvtColor(aligned,cv2.COLOR_BGR2GRAY)
            if cv2.Laplacian(gray,cv2.CV_64F).var()<40:
                raise FaceQualityError("Image appears blurred")
            if not 35 <= float(gray.mean()) <= 220:
                raise FaceQualityError("Unsuitable exposure")
            feature = self.recognizer.feature(aligned).reshape(-1).astype(np.float64)
        norm = np.linalg.norm(feature)
        if not np.isfinite(feature).all() or not np.isfinite(norm) or norm<=0:
            raise FaceQualityError("Invalid model output")
        return feature/norm

    def compare(self, reference, probe):
        score = cosine_similarity(self.embedding(reference), self.embedding(probe))
        return {"similarity": score, "liveness": "not_evaluated", "access_authorized": False}
