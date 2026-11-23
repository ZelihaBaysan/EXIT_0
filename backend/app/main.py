import sys
import os
from pathlib import Path
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Ensure parent directory is in sys.path
BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from app.database import engine, Base, SessionLocal
from app.config import PROJECT_TITLE, ACADEMIC_SUBTITLE
from app.routers import sessions, scenes, decisions, analysis, methodology


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Ensure database is seeded on startup
    from seed_database import seed_all
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_all(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title=PROJECT_TITLE,
    description=ACADEMIC_SUBTITLE,
    version="1.0.0",
    lifespan=lifespan,
)

# Enable CORS for local dev
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routers
app.include_router(sessions.router)
app.include_router(scenes.router)
app.include_router(decisions.router)
app.include_router(analysis.router)
app.include_router(methodology.router)


@app.get("/api/health")
def health_check():
    return {
        "status": "ONLINE",
        "system": PROJECT_TITLE,
        "academic_title": ACADEMIC_SUBTITLE,
        "mode": "DISASTER_EVACUATION_SIMULATION_DSS",
    }
