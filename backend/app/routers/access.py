from typing import Literal
from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, ConfigDict
from sqlalchemy import select, func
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
    student_number: str
    full_name: str
    department: str
    operator: str

def serialize(event, student, operator):
    return dict(id=event.id,student_id=event.student_id,operator_id=event.operator_id,direction=event.direction,method=event.method,created_at=event.created_at.isoformat()+"Z",student_number=student.student_number,full_name=student.full_name,department=student.department,operator=operator.username)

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
    return serialize(event,student,user)

@router.get("/events",response_model=list[EventOutput])
def events(limit:int=Query(50,ge=1,le=100),offset:int=Query(0,ge=0),user:User=Depends(current_user),db:Session=Depends(get_db)):
    if user.role not in ("admin","security"):
        raise HTTPException(403,"Operator role required")
    return [serialize(e,s,u) for e,s,u in db.execute(select(AccessEvent,Student,User).join(Student,Student.id==AccessEvent.student_id).join(User,User.id==AccessEvent.operator_id).order_by(AccessEvent.created_at.desc(),AccessEvent.id.desc()).offset(offset).limit(limit))]

@router.get("/lookup")
def lookup(student_number:str=Query(min_length=1,max_length=50),user:User=Depends(current_user),db:Session=Depends(get_db)):
    if user.role not in ("admin","security"):
        raise HTTPException(403,"Operator role required")
    s=db.scalar(select(Student).where(Student.student_number==student_number.strip()))
    if s is None:
        raise HTTPException(404,"Student not found")
    return dict(student_number=s.student_number,full_name=s.full_name,department=s.department,year=s.year,active=s.active)

@router.get("/summary")
def summary(user:User=Depends(current_user),db:Session=Depends(get_db)):
    if user.role not in ("admin","security"):
        raise HTTPException(403,"Operator role required")
    start=(now()+timedelta(hours=3)).replace(hour=0,minute=0,second=0,microsecond=0)-timedelta(hours=3)
    rows=dict(db.execute(select(AccessEvent.direction,func.count()).where(AccessEvent.created_at>=start,AccessEvent.created_at<start+timedelta(days=1)).group_by(AccessEvent.direction)).all())
    return dict(entries=rows.get("entry",0),exits=rows.get("exit",0),timezone="Asia/Baghdad")

from sqlalchemy import update
from sqlalchemy.exc import IntegrityError
from app.models import PendingMovement, MovementPortrait, Enrollment
from app.auth import admin
from app.routers.enrollment import Registration
from app.audit import record as audit_record
class PendingRegistration(Registration):
    enrollment_id: int | None = None
import base64
class PendingInput(BaseModel):
    enrollment_id: int | None = None
    direction: Literal["entry","exit"]
    confirmed: Literal[True]
@router.post("/pending",status_code=201)
def pending_create(data:PendingInput,user=Depends(current_user),db:Session=Depends(get_db)):
    if user.role not in ("admin","security"):raise HTTPException(403,"Operator role required")
    p=PendingMovement(direction=data.direction,operator_id=user.id,created_at=now())
    db.add(p);db.flush()
    if data.enrollment_id is not None:
        if user.role!="admin":raise HTTPException(403,"Admin required for portraits")
        photo=db.get(Enrollment,data.enrollment_id)
        if not photo or photo.student_id is not None:raise HTTPException(409,"Portrait unavailable")
        db.add(MovementPortrait(movement_id=p.id,enrollment_id=photo.id))
    audit_record(db,user.id,"movement.pending",p.id)
    try:db.commit()
    except IntegrityError:db.rollback();raise HTTPException(409,"Portrait already linked")
    return {"id":p.id}
@router.get("/pending")
def pending_list(offset:int=Query(0,ge=0),user=Depends(current_user),db:Session=Depends(get_db)):
    if user.role not in ("admin","security"):raise HTTPException(403,"Operator role required")
    q=select(PendingMovement,Enrollment).outerjoin(MovementPortrait,MovementPortrait.movement_id==PendingMovement.id).outerjoin(Enrollment,Enrollment.id==MovementPortrait.enrollment_id).where(PendingMovement.resolved_event_id.is_(None)).order_by(PendingMovement.id.desc()).offset(offset).limit(50)
    return [{"id":p.id,"direction":p.direction,"created_at":p.created_at.isoformat()+"Z","photo":base64.b64encode(e.photo).decode() if e and user.role=="admin" else None,"enrollment_id":e.id if e and user.role=="admin" else None} for p,e in db.execute(q)]
@router.post("/pending/{id}/register")
def pending_register(id:int,data:PendingRegistration,user=Depends(admin),db:Session=Depends(get_db)):
    p=db.get(PendingMovement,id)
    if not p or p.resolved_event_id is not None:raise HTTPException(409,"Movement not pending")
    fields={k:v.strip() if isinstance(v,str) else v for k,v in data.model_dump(exclude={"enrollment_id"}).items()}
    if not all(fields.values()):raise HTTPException(422,"Complete all fields")
    try:
        s=Student(**fields,active=True);db.add(s);db.flush()
        e=AccessEvent(student_id=s.id,operator_id=p.operator_id,direction=p.direction,method="manual_confirmation",created_at=p.created_at)
        db.add(e);db.flush()
        result=db.execute(update(PendingMovement).where(PendingMovement.id==id,PendingMovement.resolved_event_id.is_(None)).values(resolved_event_id=e.id))
        if result.rowcount!=1:db.rollback();raise HTTPException(409,"Movement already resolved")
        attached=db.get(MovementPortrait,id)
        enrollment_id=attached.enrollment_id if attached else data.enrollment_id
        if enrollment_id is not None:
            photo=db.execute(update(Enrollment).where(Enrollment.id==enrollment_id,Enrollment.student_id.is_(None)).values(student_id=s.id))
            if photo.rowcount!=1:db.rollback();raise HTTPException(409,"Registration photo unavailable")
            if not attached:db.add(MovementPortrait(movement_id=id,enrollment_id=enrollment_id))
        audit_record(db,user.id,"movement.register",id);db.commit()
    except IntegrityError:db.rollback();raise HTTPException(409,"Student number already exists")
    return {"student_id":s.id,"event_id":e.id}

class LinkMovement(BaseModel):
    student_number: str
    confirmed: Literal[True]
@router.post("/pending/{id}/link")
def pending_link(id:int,data:LinkMovement,user=Depends(admin),db:Session=Depends(get_db)):
    p=db.get(PendingMovement,id)
    if not p or p.resolved_event_id is not None:raise HTTPException(409,"Movement not pending")
    s=db.scalar(select(Student).where(Student.student_number==data.student_number.strip(),Student.active.is_(True)))
    if s is None:raise HTTPException(404,"Active student not found")
    e=AccessEvent(student_id=s.id,operator_id=p.operator_id,direction=p.direction,method="manual_confirmation",created_at=p.created_at)
    db.add(e);db.flush()
    result=db.execute(update(PendingMovement).where(PendingMovement.id==id,PendingMovement.resolved_event_id.is_(None)).values(resolved_event_id=e.id))
    if result.rowcount!=1:db.rollback();raise HTTPException(409,"Movement already resolved")
    audit_record(db,user.id,"movement.link",id);db.commit()
    return {"student_id":s.id,"event_id":e.id}
