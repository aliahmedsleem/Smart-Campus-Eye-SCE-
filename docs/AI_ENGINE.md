# Offline AI verification milestone

Install from backend: python -m pip install -r requirements-ai.txt.

Obtain YuNet face_detection_yunet_2023mar.onnx and SFace face_recognition_sface_2021dec.onnx from the official OpenCV Zoo repository, checking exact weight licenses and integrity. Store locally under weights/ (ignored by git).

Run from backend:
```
python scripts/verify_pair.py --detector ../weights/face_detection_yunet_2023mar.onnx --recognizer ../weights/face_recognition_sface_2021dec.onnx --reference reference.jpg --probe probe.jpg --consent
```

Only use images with informed consent. The CLI compares a claimed identity's reference with a probe, does not search a gallery, and stores no images or templates. It reports cosine similarity, not a probability or an access decision. Quality cutoffs are provisional heuristics, not calibrated guarantees. Liveness is not implemented. Real model inference and demographic/pose/lighting evaluation require local weights and consented test data. No production access authorization is supported.
