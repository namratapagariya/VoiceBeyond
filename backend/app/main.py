# Why: the FastAPI app: CORS, health check, and the routers.
from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.routes import auth, users  # 0.3: added users
from app.routes import auth, users, onboarding

app = FastAPI(title="VoiceBeyond API")

# CORS: allow only our own frontend to call this API from the browser.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)   # 0.2: /api/auth/...
app.include_router(users.router)  # 0.3: /api/users/...

app.include_router(onboarding.router)
@app.get("/api/health")
def health(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"status": "ok", "database": "connected"}