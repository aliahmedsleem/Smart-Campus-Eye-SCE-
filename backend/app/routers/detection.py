from threading import Lock
from time import perf_counter
from app.vision.telemetry import timings
from fastapi import APIRouter, Depends, HTTPException, Request
from starlette.concurrency import run_in_threadpool
from app.auth import current_user
from app.vision.diagnostics import WEIGHTS,NAMES
from app.vision.detection import Detector

router=APIRouter(tags=["Face localization"])
lock=Lock()
detector=None
MAX_BYTES=1_000_000

def analyze(data):
    global detector
    import cv2
    import numpy as np
    with lock:
        if detector is None:
            detector=Detector(WEIGHTS/NAMES[0])
    image=cv2.imdecode(np.frombuffer(data,dtype=np.uint8),cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError("Invalid JPEG")
    return detector.analyze(image)

@router.post("/ai/detect",dependencies=[Depends(current_user)])
async def detect(request:Request):
    if request.headers.get("content-type","").split(";")[0]!="image/jpeg":
        raise HTTPException(415,"JPEG required")
    data=bytearray()
    async for chunk in request.stream():
        if len(data)+len(chunk)>MAX_BYTES:
            raise HTTPException(413,"Image too large")
        data.extend(chunk)
    if not data.startswith(b"\xff\xd8"):
        raise HTTPException(422,"Invalid JPEG")
    try:
        start=perf_counter()
        result=await run_in_threadpool(analyze,bytes(data))
        timings.record((perf_counter()-start)*1000)
        return result
    except ValueError:
        raise HTTPException(422,"Invalid image or dimensions")
    except Exception:
        raise HTTPException(503,"Detector unavailable")

from sqlalchemy import select
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Student, Enrollment
from fastapi import Query

verification_engine=None
def verify_pair(reference,probe):
    global verification_engine
    import cv2,numpy as np
    from app.vision.engine import FaceEngine,FaceQualityError
    with lock:
        if verification_engine is None:verification_engine=FaceEngine(*(WEIGHTS/n for n in NAMES))
    images=[cv2.imdecode(np.frombuffer(x,np.uint8),cv2.IMREAD_COLOR) for x in (reference,probe)]
    if any(x is None for x in images):raise ValueError("Invalid image")
    result=verification_engine.compare(*images)
    localization=analyze(probe)
    if len(localization['faces'])!=1:raise ValueError('Exactly one localized face required')
    return {**result,'box':localization['faces'][0]['box']}

@router.post("/ai/verify")
async def verify(request:Request,student_number:str=Query(min_length=1,max_length=50),consent:bool=Query(False),user=Depends(current_user),db:Session=Depends(get_db)):
    if user.role not in ("admin","security"):raise HTTPException(403,"Operator required")
    if not consent:raise HTTPException(422,"Participant consent required")
    row=db.execute(select(Student,Enrollment).join(Enrollment,Enrollment.student_id==Student.id).where(Student.student_number==student_number.strip(),Student.active.is_(True))).first()
    if not row:raise HTTPException(404,"Active student with registration portrait not found")
    if request.headers.get("content-type","").split(";")[0]!="image/jpeg":raise HTTPException(415,"JPEG required")
    data=bytearray()
    async for chunk in request.stream():
        if len(data)+len(chunk)>MAX_BYTES:raise HTTPException(413,"Image too large")
        data.extend(chunk)
    if not data.startswith(b"\xff\xd8"):raise HTTPException(422,"Invalid JPEG")
    student,portrait=row
    try:result=await run_in_threadpool(verify_pair,portrait.photo,bytes(data))
    except ValueError as e:raise HTTPException(422,str(e))
    except Exception:raise HTTPException(503,"Verification unavailable")
    matched=result["similarity"]>=0.363
    return {"box":result["box"],"matched":matched,"name":student.full_name if matched else None,"similarity":result["similarity"],"threshold":0.363,"liveness":"not_evaluated","access_authorized":False}
