# Why: temporary login codes. We store a HASH, never the plain OTP.
from datetime import datetime

from sqlalchemy import DateTime, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class OtpCode(Base):
    __tablename__ = "otp_codes"

    id: Mapped[int] = mapped_column(primary_key=True)

    # Linked by email (not user_id) because a new visitor has no user row yet.
    # The user row is created only AFTER the OTP is verified.
    email: Mapped[str] = mapped_column(String(255), index=True)

    # Hashed OTP. If the DB leaks, attackers still can't read valid codes.
    code_hash: Mapped[str] = mapped_column(String(255))

    # After this time the code is useless (about 5 minutes after creation).
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))

    # Counts wrong guesses; after a limit we block this code (brute-force defence).
    attempts: Mapped[int] = mapped_column(Integer, default=0, server_default="0")

    # Set when used, so one OTP cannot be reused (replay defence).
    used_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
