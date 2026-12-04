from fastapi import APIRouter
router = APIRouter(tags=["System"])

@router.get("/health")
def health():
    return {"status": "ok", "service": "smart-campus-eye", "version": "0.1.0"}
