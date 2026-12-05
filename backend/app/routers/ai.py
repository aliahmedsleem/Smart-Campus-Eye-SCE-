from fastapi import APIRouter
from app.vision.diagnostics import inspect_models
router = APIRouter(tags=["AI diagnostics"])

@router.get("/ai/status")
def ai_status():
    return inspect_models()
