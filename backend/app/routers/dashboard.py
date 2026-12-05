from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Student, AccessEvent
from app.auth import now
from datetime import timedelta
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
    day_start=(now()+timedelta(hours=3)).replace(hour=0,minute=0,second=0,microsecond=0)-timedelta(hours=3)
    return Summary(enrolled_students=db.scalar(select(func.count()).select_from(Student)) or 0,connected_cameras=0,access_events_today=db.scalar(select(func.count()).select_from(AccessEvent).where(AccessEvent.created_at>=day_start,AccessEvent.created_at<day_start+timedelta(days=1))) or 0,pending_reviews=0,live_data=False)

@router.get("/dashboard/activity",dependencies=[Depends(current_user)])
def activity(db:Session=Depends(get_db)):
    today=(now()+timedelta(hours=3)).replace(hour=0,minute=0,second=0,microsecond=0)
    result=[]
    for i in range(6,-1,-1):
        day=today-timedelta(days=i)
        start=day-timedelta(hours=3)
        counts=dict(db.execute(select(AccessEvent.direction,func.count()).where(AccessEvent.created_at>=start,AccessEvent.created_at<start+timedelta(days=1)).group_by(AccessEvent.direction)).all())
        result.append(dict(date=day.date().isoformat(),entries=counts.get("entry",0),exits=counts.get("exit",0)))
    return {"timezone":"Asia/Baghdad","days":result}
