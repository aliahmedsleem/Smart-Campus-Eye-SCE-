from sqlalchemy import LargeBinary, String, Boolean, Integer, ForeignKey, DateTime
from sqlalchemy.orm import Mapped, mapped_column
from .database import Base
from datetime import datetime

class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(80), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(512))
    role: Mapped[str] = mapped_column(String(20), default="security")
    active: Mapped[bool] = mapped_column(Boolean, default=True)

class SessionToken(Base):
    __tablename__ = "session_tokens"
    digest: Mapped[str] = mapped_column(String(64), primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime, index=True)

class Student(Base):
    __tablename__ = "students"
    id: Mapped[int] = mapped_column(primary_key=True)
    student_number: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    full_name: Mapped[str] = mapped_column(String(160))
    department: Mapped[str] = mapped_column(String(120))
    year: Mapped[int] = mapped_column(Integer)
    active: Mapped[bool] = mapped_column(Boolean, default=True)


class AccessEvent(Base):
    __tablename__ = "access_events"
    id: Mapped[int] = mapped_column(primary_key=True)
    student_id: Mapped[int] = mapped_column(ForeignKey("students.id"), index=True)
    operator_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    direction: Mapped[str] = mapped_column(String(8))
    method: Mapped[str] = mapped_column(String(32))
    created_at: Mapped[datetime] = mapped_column(DateTime, index=True)

class StudentCredential(Base):
    __tablename__ = "student_credentials"
    student_id: Mapped[int] = mapped_column(ForeignKey("students.id"), primary_key=True)
    digest: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    issued_at: Mapped[datetime] = mapped_column(DateTime)
    active: Mapped[bool] = mapped_column(Boolean, default=True)

class AuditEvent(Base):
    __tablename__="audit_events"
    id: Mapped[int]=mapped_column(primary_key=True)
    actor_id: Mapped[int | None]=mapped_column(Integer,nullable=True)
    action: Mapped[str]=mapped_column(String(64),index=True)
    target_id: Mapped[int | None]=mapped_column(Integer,nullable=True)
    created_at: Mapped[datetime]=mapped_column(DateTime,index=True)

class Experiment(Base):
    __tablename__="experiments"
    id: Mapped[int]=mapped_column(primary_key=True)
    title: Mapped[str]=mapped_column(String(120))
    conditions: Mapped[str]=mapped_column(String(500))
    samples_json: Mapped[str]=mapped_column(String(8192))
    operator_id: Mapped[int]=mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime]=mapped_column(DateTime,index=True)

class Enrollment(Base):
    __tablename__="enrollments"
    id: Mapped[int]=mapped_column(primary_key=True)
    photo: Mapped[bytes]=mapped_column(LargeBinary)
    student_id: Mapped[int | None]=mapped_column(ForeignKey("students.id"),nullable=True,unique=True)
    operator_id: Mapped[int]=mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime]=mapped_column(DateTime)

class PendingMovement(Base):
    __tablename__="pending_movements"
    id: Mapped[int]=mapped_column(primary_key=True)
    direction: Mapped[str]=mapped_column(String(8))
    operator_id: Mapped[int]=mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime]=mapped_column(DateTime,index=True)
    resolved_event_id: Mapped[int | None]=mapped_column(ForeignKey("access_events.id"),nullable=True,unique=True)

class MovementPortrait(Base):
    __tablename__="movement_portraits"
    movement_id: Mapped[int]=mapped_column(ForeignKey("pending_movements.id"),primary_key=True)
    enrollment_id: Mapped[int]=mapped_column(Integer,unique=True)
