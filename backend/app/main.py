from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import auth_routes, job_routes, resume_routes, dashboard_routes
from app.core.config import settings
from database.init_db import init_db

api = FastAPI(title="Resume Review Assistant", version="0.1.0")


@api.on_event("startup")
def on_startup():
    init_db()


@api.get("/")
def root():
    return {"status": "ok", "service": "Resume Review Assistant API"}


api.include_router(auth_routes.router)
api.include_router(job_routes.router)
api.include_router(resume_routes.router)
api.include_router(dashboard_routes.router)

app = CORSMiddleware(
    app=api,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
