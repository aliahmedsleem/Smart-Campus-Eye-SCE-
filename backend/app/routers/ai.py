from fastapi import APIRouter,Depends
from app.auth import current_user,admin
from app.vision.diagnostics import cached_status
from app.vision.telemetry import timings
router=APIRouter(tags=["AI diagnostics"])
@router.get("/ai/status")
def ai_status():
    return cached_status()
@router.get("/ai/performance",dependencies=[Depends(current_user)])
def performance():
    return timings.summary()

@router.get("/ai/performance/samples",dependencies=[Depends(admin)])
def samples():
    return {"samples_ms":timings.snapshot(),"scope":"Recent successful detection requests in this API process; includes queue, decoding and detection, excludes upload"}
