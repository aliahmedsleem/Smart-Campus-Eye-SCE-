"""Local model readiness; no image processing or biometric collection."""
from pathlib import Path

WEIGHTS = Path(__file__).resolve().parents[3] / "weights"
NAMES = ("face_detection_yunet_2023mar.onnx", "face_recognition_sface_2021dec.onnx")

def inspect_models(directory=None):
    directory = Path(directory) if directory is not None else WEIGHTS
    paths = [directory / name for name in NAMES]
    result = {"status": "not_configured", "models": {p.name: p.is_file() for p in paths}, "liveness": "not_configured", "access_enabled": False}
    if not all(result["models"].values()):
        return result
    try:
        from .engine import FaceEngine
        FaceEngine(*paths)
    except ImportError:
        result["status"] = "dependencies_missing"
    except Exception:
        result["status"] = "load_failed"
    else:
        result["status"] = "ready"
    return result
