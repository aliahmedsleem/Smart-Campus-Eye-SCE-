# Smart Campus Eye (SCE)
AI-assisted campus access management research prototype.

## Features
- Authenticated student directory and manual access event records.
- Revocable QR credentials and browser-local QR scanning.
- Webcam face localization and image-quality diagnostics with YuNet.
- Offline SFace pair comparison and similarity-score evaluation.
- No automatic identity search, physical gate actuation or validated liveness.

## Windows setup (PowerShell)
Clone the develop branch, then:
```powershell
cd backend
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-ai.txt
.\.venv\Scripts\python.exe scripts/download_face_models.py
.\.venv\Scripts\python.exe scripts/check_ai.py
.\.venv\Scripts\python.exe scripts/create_admin.py
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```
In a second terminal from the repository root:
```powershell
cd frontend
npm install
npm run build
npm run dev
```
Open http://127.0.0.1:5173. API docs: http://127.0.0.1:8000/api/docs.

## Validation
Previous commit 63c1bde: GitHub Actions run 47481106430 passed 21 backend tests and frontend build. Physical camera and model benchmarks remain unverified. See docs/ for architecture, evaluation and limitations. Use synthetic student records for demonstrations. Obtain consent before capturing faces. Never commit credentials, databases, model weights or personal data.
