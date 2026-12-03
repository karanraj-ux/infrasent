import os
import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.core.config import settings
from app.core.database import engine, Base, SessionLocal, ensure_sqlite_migrations
from app.models import entities  # register models with Base
from app.services.agent_orchestrator import agent_orchestrator
from app.routers import (
    auth,
    complaints,
    ai,
    departments,
    officers,
    analytics,
    notifications,
    headless_sync,
    agents
)

# Initialize database schema & idempotent migrations
Base.metadata.create_all(bind=engine)
ensure_sqlite_migrations()


async def _watchdog_loop():
    agent_orchestrator.watchdog_active = True
    while True:
        try:
            db = SessionLocal()
            try:
                agent_orchestrator.run_watchdog_sweep(db, record_even_if_idle=(agent_orchestrator.sweep_count == 0))
            finally:
                db.close()
        except Exception as e:
            print(f"[InfraSent Watchdog] Sweep error: {e}")
        await asyncio.sleep(45)


@asynccontextmanager
async def lifespan(app: FastAPI):
    task = asyncio.create_task(_watchdog_loop())
    try:
        yield
    finally:
        agent_orchestrator.watchdog_active = False
        task.cancel()


app = FastAPI(
    title="InfraSent Autonomous Engine",
    description=settings.PROJECT_DESCRIPTION,
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# CORS setup
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount Uploads directory for static media delivery
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=settings.UPLOAD_DIR), name="uploads")

# Include API Routers
app.include_router(auth.router, prefix=settings.API_V1_STR)
app.include_router(complaints.router, prefix=settings.API_V1_STR)
app.include_router(ai.router, prefix=settings.API_V1_STR)
app.include_router(departments.router, prefix=settings.API_V1_STR)
app.include_router(officers.router, prefix=settings.API_V1_STR)
app.include_router(analytics.router, prefix=settings.API_V1_STR)
app.include_router(notifications.router, prefix=settings.API_V1_STR)
app.include_router(headless_sync.router, prefix=settings.API_V1_STR)
app.include_router(agents.router, prefix=settings.API_V1_STR)
app.include_router(agents.portal_router)


@app.get("/")
def root():
    return {
        "system": "InfraSent Autonomous Engine",
        "version": "2.0.0",
        "status": "online",
        "watchdog_active": agent_orchestrator.watchdog_active,
        "docs": "/docs",
        "api_prefix": settings.API_V1_STR
    }


@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "database": "connected",
        "ai_engine": "ready",
        "watchdog_active": agent_orchestrator.watchdog_active,
        "watchdog_sweeps": agent_orchestrator.sweep_count,
        "version": "2.0.0"
    }
