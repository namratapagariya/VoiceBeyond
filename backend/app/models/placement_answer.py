# Why: remembers what the parent ticked, so a refresh or a later retake keeps their answers.
from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class PlacementAnswer(Base):
    __tablename__ = "placement_answers"
    # One answer per user per item; answering again updates the same row.
    __table_args__ = (UniqueConstraint("user_id", "item_id", name="uq_placement_user_item"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    item_id: Mapped[int] = mapped_column(ForeignKey("placement_items.id", ondelete="CASCADE"))
    knows: Mapped[bool] = mapped_column(Boolean)
    answered_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())