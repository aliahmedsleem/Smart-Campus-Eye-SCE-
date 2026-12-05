"""Check local model readiness without collecting biometric data."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import json
from app.vision.diagnostics import inspect_models

if __name__ == "__main__":
    result = inspect_models()
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["status"] == "ready" else 1)
