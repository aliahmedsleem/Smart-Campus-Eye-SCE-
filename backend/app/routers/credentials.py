from app.audit import record
import base64
import hashlib
import io
import secrets
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.database import get_db
from app.auth import admin,current_user,now
from app.models import Student,StudentCredential,User
router=APIRouter(prefix="/credentials",tags=["Student credentials"])

def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()

@router.post("/{student_id}/issue")
def issue(student_id:int,user:User=Depends(admin),db:Session=Depends(get_db)):
    import qrcode
    student=db.get(Student,student_id)
    if not student or not student.active:
        raise HTTPException(404,"Active student not found")
    token="SCE1:"+secrets.token_urlsafe(32)
    image=qrcode.make(token)
    buffer=io.BytesIO()
    image.save(buffer,format="PNG")
    credential=db.get(StudentCredential,student_id)
    if credential is None:
        credential=StudentCredential(student_id=student_id,digest=digest(token),issued_at=now(),active=True)
        db.add(credential)
    else:
        credential.digest=digest(token)
        credential.issued_at=now()
        credential.active=True
    record(db,user.id,'credential.issue',student_id)
    db.commit()
    return dict(qr_png=base64.b64encode(buffer.getvalue()).decode(),student_number=student.student_number,full_name=student.full_name,department=student.department)

@router.post("/{student_id}/revoke")
def revoke(student_id:int,user:User=Depends(admin),db:Session=Depends(get_db)):
    credential=db.get(StudentCredential,student_id)
    if credential is None:
        raise HTTPException(404,"Credential not found")
    credential.active=False
    record(db,user.id,'credential.revoke',student_id)
    db.commit()
    return {"revoked":True}

class Scan(BaseModel):
    token:str=Field(min_length=10,max_length=100)

@router.post("/resolve")
def resolve(data:Scan,user:User=Depends(current_user),db:Session=Depends(get_db)):
    if user.role not in ("admin","security"):
        raise HTTPException(403,"Operator role required")
    row=db.execute(select(StudentCredential,Student).join(Student,Student.id==StudentCredential.student_id).where(StudentCredential.digest==digest(data.token),StudentCredential.active.is_(True),Student.active.is_(True))).first()
    if row is None:
        raise HTTPException(404,"Invalid or revoked credential")
    s=row[1]
    return dict(student_number=s.student_number,full_name=s.full_name,department=s.department,year=s.year,active=s.active)
