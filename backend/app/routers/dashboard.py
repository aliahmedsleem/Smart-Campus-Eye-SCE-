from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Student
from app.auth import current_user
router = APIRouter(tags=["Dashboard"])
class Summary(BaseModel):
    enrolled_students: int
    connected_cameras: int
    access_events_today: int
    pending_reviews: int
    live_data: bool
@router.get("/dashboard/summary",response_model=Summary,dependencies=[Depends(current_user)])
def summary(db:Session=Depends(get_db)):
    return Summary(enrolled_students=db.scalar(select(func.count()).select_from(Student)) or 0,connected_cameras=0,access_events_today=0,pending_reviews=0,live_data=False)
