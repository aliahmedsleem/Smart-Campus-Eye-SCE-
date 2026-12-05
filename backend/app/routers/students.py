from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field, ConfigDict
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Student
from app.auth import admin, current_user

router = APIRouter(prefix="/students", tags=["Students"])

class StudentInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    student_number: str = Field(min_length=1,max_length=50)
    full_name: str = Field(min_length=1,max_length=160)
    department: str = Field(min_length=1,max_length=120)
    year: int = Field(ge=1,le=8)
    active: bool = True

class StudentOutput(StudentInput):
    model_config = ConfigDict(from_attributes=True)
    id: int

@router.get("",response_model=list[StudentOutput],dependencies=[Depends(current_user)])
def list_students(offset: int=Query(0,ge=0), limit: int=Query(50,ge=1,le=100), db: Session=Depends(get_db)):
    return list(db.scalars(select(Student).order_by(Student.id).offset(offset).limit(limit)))

@router.post("",status_code=201,response_model=StudentOutput,dependencies=[Depends(admin)])
def create_student(data: StudentInput, db: Session=Depends(get_db)):
    student=Student(**data.model_dump())
    db.add(student)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409,"Student number already exists")
    return student

@router.put("/{student_id}",response_model=StudentOutput,dependencies=[Depends(admin)])
def update_student(student_id: int,data: StudentInput,db: Session=Depends(get_db)):
    student=db.get(Student,student_id)
    if not student:
        raise HTTPException(404,"Student not found")
    for key,value in data.model_dump().items():
        setattr(student,key,value)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409,"Student number already exists")
    return student

import base64
from app.models import Enrollment, AccessEvent

@router.get("/{student_id}/profile",dependencies=[Depends(admin)])
def student_profile(student_id:int,offset:int=Query(0,ge=0),db:Session=Depends(get_db)):
    student=db.get(Student,student_id)
    if student is None:raise HTTPException(404,"Student not found")
    portrait=db.scalar(select(Enrollment).where(Enrollment.student_id==student_id))
    events=list(db.scalars(select(AccessEvent).where(AccessEvent.student_id==student_id).order_by(AccessEvent.created_at.desc(),AccessEvent.id.desc()).offset(offset).limit(21)))
    return {"student":StudentOutput.model_validate(student).model_dump(),"photo":base64.b64encode(portrait.photo).decode() if portrait else None,"events":[{"id":e.id,"direction":e.direction,"created_at":e.created_at.isoformat()+"Z","method":e.method} for e in events[:20]],"more":len(events)>20}
