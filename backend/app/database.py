# Why: this file is the ONLY place that knows how to connect to PostgreSQL.
# Every route asks for a "session" (a short conversation with the database).
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.config import settings

# Engine = the connection pool to PostgreSQL.
# pool_pre_ping checks a connection is alive before using it (avoids stale-connection errors).
engine = create_engine(settings.database_url, pool_pre_ping=True)

# SessionLocal creates one session per request.
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def get_db():
    """FastAPI dependency: open a session for one request, always close it after."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
