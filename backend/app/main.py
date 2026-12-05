from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routers import health, dashboard, ai, auth, students, detection, access, credentials, system, users, audit, experiments, enrollment
from .database import initialize

@asynccontextmanager
async def lifespan(app):
    initialize()
    yield

app = FastAPI(title="Smart Campus Eye API", version="0.3.0", docs_url="/api/docs", lifespan=lifespan)
app.add_middleware(CORSMiddleware,allow_origins=["http://localhost:5173","http://127.0.0.1:5173"],allow_credentials=False,allow_methods=["GET","POST","PUT"],allow_headers=["Content-Type","Authorization"])
for module in (health,dashboard,ai,auth,students,detection,access,credentials,system,users,audit,experiments,enrollment):
    app.include_router(module.router,prefix="/api")
