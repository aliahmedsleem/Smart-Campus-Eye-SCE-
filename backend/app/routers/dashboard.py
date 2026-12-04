from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter(tags=["Dashboard"])

class Summary(BaseModel):
    enrolled_students: int
    connected_cameras: int
    access_events_today: int
    pending_reviews: int
    live_data: bool

@router.get("/dashboard/summary", response_model=Summary)
def summary() -> Summary:
    # Deliberately return empty state: never fabricate biometric or security events.
    return Summary(enrolled_students=0, connected_cameras=0, access_events_today=0, pending_reviews=0, live_data=False)
