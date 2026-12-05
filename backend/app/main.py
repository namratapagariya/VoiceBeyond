# Why: the FastAPI app itself. For now: CORS + a health check that proves
# the server AND the database are both reachable.
from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db

app = FastAPI(title="VoiceBeyond API")

# CORS: browsers block a page on :5173 from calling an API on :8000 unless the
# API explicitly allows that origin. We allow only our own frontend.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health(db: Session = Depends(get_db)):
    # "SELECT 1" is the smallest possible query: if it works, the DB connection works.
    db.execute(text("SELECT 1"))
    return {"status": "ok", "database": "connected"}
