# Smart Campus Eye (SCE)

AI-assisted campus access management and **consent-based** face verification, built with FastAPI and React.

> Under active development. Facial recognition is not yet configured for production access decisions. Use manual verification until security and biometric performance have been validated.

## Architecture
- `backend/` FastAPI application, data models, APIs, role separation.
- `frontend/` React + TypeScript, responsive English-language administrative UI.
- `ai_engine/` optional, independently evaluated facial verification pipeline.
- `docs/` architecture, evaluation and privacy safeguards.

## Principles
- Enrollment only with informed consent and non-biometric alternatives.
- Human review for uncertain, unknown and spoof-suspected results.
- Deny automated access in the absence of proven liveness and identity checks.
- Minimal biometric retention; encryption, access logs and deletion workflows.
- Never treat an unrecognized person as a threat by default.

## Development
See `docs/ARCHITECTURE.md` and individual service setup instructions when available.
