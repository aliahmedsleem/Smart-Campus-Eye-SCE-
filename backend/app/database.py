import os
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

ROOT = Path(__file__).resolve().parents[1]
URL = os.environ.get("SCE_DATABASE_URL", "sqlite:///" + (ROOT / "sce.db").as_posix())
engine = create_engine(URL, connect_args={"check_same_thread": False} if URL.startswith("sqlite:") else {})
Session = sessionmaker(bind=engine, expire_on_commit=False)

class Base(DeclarativeBase):
    pass

def get_db():
    with Session() as db:
        yield db

def initialize():
    from . import models
    Base.metadata.create_all(engine)
