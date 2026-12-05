# Why: the users table. Each class attribute is a column.
from datetime import datetime

from sqlalchemy import DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)

    # unique + index: no duplicate accounts, and fast lookup at login time.
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)

    # Interface language. Default English until the user picks (step 0.3).
    # Valid values: 'en', 'hi', 'mr'.
    language: Mapped[str] = mapped_column(String(5), default="en", server_default="en")

    # Learning path: 'parent' or 'self'. NULL = not chosen yet (step 0.4).
    path: Mapped[str | None] = mapped_column(String(10), nullable=True)

    # Set by the database itself, so the time is consistent and not client-dependent.
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
