import base64
from typing import Literal
from fastapi import APIRouter,Depends,HTTPException,Query
from pydantic import BaseModel,Field
from sqlalchemy import select,delete,update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.auth import admin,now
from app.database import get_db
from app.models import Enrollment,Student
from app.audit import record
router=APIRouter(tags=["Enrollment"])
class Capture(BaseModel):
    consent:Literal[True]
    photo:str=Field(max_length=350000)
class Registration(BaseModel):
    student_number:str=Field(min_length=1,max_length=50)
    full_name:str=Field(min_length=1,max_length=160)
    department:str=Field(min_length=1,max_length=120)
    year:int=Field(ge=1,le=8)
@router.post("/enrollment",status_code=201)
def capture(body:Capture,actor=Depends(admin),db:Session=Depends(get_db)):
    try:
        import cv2,numpy as np
        raw=base64.b64decode(body.photo,validate=True)
        if len(raw)>250000 or not raw.startswith(b"\xff\xd8"):raise ValueError()
        image=cv2.imdecode(np.frombuffer(raw,np.uint8),cv2.IMREAD_COLOR)
        if image is None or max(image.shape[:2])>1024:raise ValueError()
        ok,encoded=cv2.imencode(".jpg",image,[cv2.IMWRITE_JPEG_QUALITY,85])
        if not ok:raise ValueError()
    except ImportError:raise HTTPException(503,"Image processing unavailable")
    except Exception:raise HTTPException(422,"Invalid registration JPEG")
    e=Enrollment(photo=encoded.tobytes(),operator_id=actor.id,created_at=now())
    db.add(e);db.flush();record(db,actor.id,"enrollment.capture",e.id);db.commit()
    return {"id":e.id}
@router.get("/enrollment")
def listing(registered:bool=False,offset:int=Query(0,ge=0),actor=Depends(admin),db:Session=Depends(get_db)):
    q=select(Enrollment,Student).outerjoin(Student,Student.id==Enrollment.student_id).where(Enrollment.student_id.is_not(None) if registered else Enrollment.student_id.is_(None)).order_by(Enrollment.id.desc()).offset(offset).limit(20)
    return [{"id":e.id,"photo":base64.b64encode(e.photo).decode(),"created_at":e.created_at.isoformat()+"Z","student":({"full_name":s.full_name,"student_number":s.student_number} if s else None)} for e,s in db.execute(q)]
@router.post("/enrollment/{id}/register")
def register(id:int,body:Registration,actor=Depends(admin),db:Session=Depends(get_db)):
    fields={k:v.strip() if isinstance(v,str) else v for k,v in body.model_dump().items()}
    if not all(fields.values()):raise HTTPException(422,"Complete all fields")
    try:
        s=Student(**fields,active=True);db.add(s);db.flush()
        result=db.execute(update(Enrollment).where(Enrollment.id==id,Enrollment.student_id.is_(None)).values(student_id=s.id))
        if result.rowcount!=1:db.rollback();raise HTTPException(409,"Registration no longer pending")
        record(db,actor.id,"enrollment.register",id);db.commit()
    except IntegrityError:db.rollback();raise HTTPException(409,"Student number already exists")
    return {"student_id":s.id}
@router.post("/enrollment/{id}/remove-photo")
def remove(id:int,actor=Depends(admin),db:Session=Depends(get_db)):
    result=db.execute(delete(Enrollment).where(Enrollment.id==id))
    if result.rowcount!=1:raise HTTPException(404,"Record not found")
    record(db,actor.id,"enrollment.remove_photo",id);db.commit()
    return {"removed":True}
