# Why: the placement checklist is DATA an expert can edit, not code.
from sqlalchemy import Integer, SmallInteger, String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class PlacementItem(Base):
    __tablename__ = "placement_items"

    id: Mapped[int] = mapped_column(primary_key=True)

    # Stable id used for the translation key, e.g. "m2_happy".
    item_key: Mapped[str] = mapped_column(String(60), unique=True)

    module_number: Mapped[int] = mapped_column(SmallInteger, index=True)
    sort_order: Mapped[int] = mapped_column(Integer, default=0, server_default="0")

    # draft -> approved by an expert. Only 'approved' items are shown.
    review_status: Mapped[str] = mapped_column(String(10), default="draft", server_default="draft")

    # In 1.1 this will point to the signs table, so the item can show the video.
    sign_id: Mapped[int | None] = mapped_column(Integer, nullable=True)