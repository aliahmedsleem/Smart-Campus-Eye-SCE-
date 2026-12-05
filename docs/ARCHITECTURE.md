# SCE Architecture & Security Boundaries

## First delivery
A read-only operational shell with truthful zero-data dashboard and backend health endpoint. It is **not** yet a functioning face recognition or door-actuation system. The first milestone avoids fabricated telemetry and fake detections.

## Planned components
1. **Capture adapters**: USB/UVC webcam and authenticated IP/RTSP cameras; explicit administrator configuration; no automatic surveillance enrollment.
2. **Detector**: YuNet ONNX (OpenCV Zoo) or RetinaFace where compute and licensing permit, with landmark-based alignment.
3. **Verifier**: SFace embeddings, cosine-similarity verification, configurable cohort-evaluated thresholds. Compare within an authorized set; do not equate matching with authorization.
4. **Presentation attack detection**: independently tested anti-spoofing; recognize that no detector guarantees liveness.
5. **Temporal reasoning**: track detections across frames and aggregate verification scores to reduce per-frame flicker; human review when confidence is insufficient.
6. **Policy**: zone-specific time-bound access permissions; unknown or uncertain cases go to manual verification; do not trigger physical door unlock from unverified AI outputs.
7. **Persistence**: PostgreSQL (audit events, users, roles, students, zones, camera metadata) plus protected encrypted biometric templates, configurable deletion.
8. **Streaming**: constrained camera worker queues, frame backpressure, observability, authenticated backend-to-frontend event delivery.

## Model licensing
OpenCV Zoo provides YuNet and SFace reference implementations. Verify the license of each exact model weight before redistribution. Some InsightFace pretrained ArcFace weights are restricted to non-commercial research and must not be silently substituted into a commercial system.

## Accuracy evaluation
Publish FAR, FRR, EER, ROC/DET, false-match and false-non-match rates by lighting/camera/pose, and latency distributions. Use consented disjoint identity splits and avoid identity leakage. Monitor demographic performance gaps where lawfully and appropriately evaluable. Measure spoof detection with APCER/BPCER. Target thresholds are to be chosen from a validation set; never claim an unmeasured accuracy percentage.

## Security requirements
- Device authorization, encrypted transport, role-based permissions, signed access events, audit trail.
- Biometric consent, revocation, retention limits, encryption-at-rest, data deletion and non-biometric entry alternatives.
- No default superuser credentials.
- Secure-by-default deployment: deny by default, manual fallback, liveness gate before automated entry, camera outage policy.
- Never label an unknown face as dangerous.
