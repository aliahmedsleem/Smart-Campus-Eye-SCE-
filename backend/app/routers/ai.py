from fastapi import APIRouter,Depends
from app.auth import current_user
from app.vision.diagnostics import cached_status
from app.vision.telemetry import timings
router=APIRouter(tags=["AI diagnostics"])
@router.get("/ai/status")
def ai_status():
    return cached_status()
@router.get("/ai/performance",dependencies=[Depends(current_user)])
def performance():
    return timings.summary()
