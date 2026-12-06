# Why: parent-only settings, kept out of `users` so that table stays small.
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class ParentProfile(Base):
    __tablename__ = "parent_profiles"

    id: Mapped[int] = mapped_column(primary_key=True)

    # unique: exactly one profile per user. CASCADE: deleting the user deletes this too.
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), unique=True, index=True
    )

    # 'beginner' | 'some' | 'comfortable'. NULL = not answered yet.
    knowledge_level: Mapped[str | None] = mapped_column(String(15), nullable=True)

    # Module number (0-6) where the parent starts. Plain integer for now;
    # in 1.1 the modules table arrives and we can link it.
    start_module: Mapped[int] = mapped_column(Integer, default=0, server_default="0")

    # NULL = onboarding not finished. The gate in the frontend checks this.
    onboarding_completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )