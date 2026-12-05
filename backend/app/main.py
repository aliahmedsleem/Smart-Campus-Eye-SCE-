"""Smart Campus Eye — API entry point."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routers import health, dashboard, ai

app = FastAPI(title="Smart Campus Eye API", version="0.2.0", docs_url="/api/docs")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["Content-Type"],
)
for module in (health, dashboard, ai):
    app.include_router(module.router, prefix="/api")
