from typing import Literal
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, ConfigDict
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Student, AccessEvent, User
from app.auth import current_user, now

router=APIRouter(prefix="/access",tags=["Access records"])

class EventInput(BaseModel):
    student_number: str
    direction: Literal["entry","exit"]
    confirmed: Literal[True]

class EventOutput(BaseModel):
    model_config=ConfigDict(from_attributes=True)
    id: int
    student_id: int
    operator_id: int
    direction: str
    method: str
    created_at: str

def serialize(event):
    return dict(id=event.id,student_id=event.student_id,operator_id=event.operator_id,direction=event.direction,method=event.method,created_at=event.created_at.isoformat()+"Z")

@router.post("/events",status_code=201,response_model=EventOutput)
def record(data:EventInput,user:User=Depends(current_user),db:Session=Depends(get_db)):
    if user.role not in ("admin","security"):
        raise HTTPException(403,"Operator role required")
    student=db.scalar(select(Student).where(Student.student_number==data.student_number.strip()))
    if student is None:
        raise HTTPException(404,"Student not found")
    if not student.active:
        raise HTTPException(409,"Inactive student record; manual review required")
    event=AccessEvent(student_id=student.id,operator_id=user.id,direction=data.direction,method="manual_confirmation",created_at=now())
    db.add(event)
    db.commit()
    return serialize(event)

@router.get("/events",response_model=list[EventOutput])
def events(limit:int=Query(50,ge=1,le=100),offset:int=Query(0,ge=0),user:User=Depends(current_user),db:Session=Depends(get_db)):
    if user.role not in ("admin","security"):
        raise HTTPException(403,"Operator role required")
    return [serialize(e) for e in db.scalars(select(AccessEvent).order_by(AccessEvent.id.desc()).offset(offset).limit(limit))]
