"""Smart Campus Eye — API entry point."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .routers import health, dashboard

app = FastAPI(title="Smart Campus Eye API", version="0.1.0", docs_url="/api/docs")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["Content-Type"],
)
app.include_router(health.router, prefix="/api")
app.include_router(dashboard.router, prefix="/api")
