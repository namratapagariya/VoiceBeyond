# Why: all table classes inherit from this one Base.
# Alembic looks at Base.metadata to know which tables should exist.
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass
