# Model setup

Review the official OpenCV Zoo model licenses before downloading or deploying. From backend:
```
python -m pip install -r requirements-ai.txt
python scripts/download_face_models.py
python scripts/check_ai.py
```
The downloader checks size and ONNX parsing, uses temporary files, and prints SHA-256 digests for recording. It uses upstream main, not pinned cryptographic hashes; printed digests do not independently authenticate the models. No weights are committed. GET /api/ai/status reports whether both models can be instantiated. This is a readiness check, not a measured accuracy or liveness test. No access authorization is enabled.
