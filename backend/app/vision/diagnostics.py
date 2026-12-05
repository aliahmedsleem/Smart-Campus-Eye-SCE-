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

from threading import Lock
from time import monotonic
_cache_lock=Lock()
_cached=None
_cached_at=0.0

def cached_status():
    global _cached,_cached_at
    with _cache_lock:
        if _cached is None or monotonic()-_cached_at>=60:
            _cached=inspect_models()
            _cached_at=monotonic()
        return {**_cached,'models':dict(_cached['models'])}
