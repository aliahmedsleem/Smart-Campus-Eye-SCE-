"""Download official OpenCV Zoo model files for local evaluation."""
from pathlib import Path
from urllib.request import urlopen
import shutil
import hashlib
import tempfile

ROOT = Path(__file__).resolve().parents[2] / "weights"
MODELS = {
    "face_detection_yunet_2023mar.onnx": ("face_detection_yunet", 100_000, 2_000_000),
    "face_recognition_sface_2021dec.onnx": ("face_recognition_sface", 10_000_000, 60_000_000),
}

def main():
    ROOT.mkdir(parents=True, exist_ok=True)
    for name, (folder, minimum, maximum) in MODELS.items():
        url = f"https://media.githubusercontent.com/media/opencv/opencv_zoo/main/models/{folder}/{name}"
        target = ROOT / name
        with tempfile.NamedTemporaryFile(dir=ROOT, delete=False) as f:
            temporary = Path(f.name)
        try:
            with urlopen(url, timeout=60) as response, temporary.open("wb") as out:
                size = 0
                while chunk := response.read(1024 * 1024):
                    size += len(chunk)
                    if size > maximum:
                        raise ValueError("Model exceeds expected size")
                    out.write(chunk)
            if size < minimum:
                raise ValueError("Incomplete model or Git LFS pointer")
            import cv2
            cv2.dnn.readNetFromONNX(str(temporary))
            digest = hashlib.sha256(temporary.read_bytes()).hexdigest()
            temporary.replace(target)
            print(f"{name}: {size:,} bytes; SHA256={digest}")
        finally:
            temporary.unlink(missing_ok=True)
    print("Model files parsed successfully. Run check_ai.py next.")

if __name__ == "__main__":
    main()
