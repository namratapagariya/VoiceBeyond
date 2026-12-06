# Why: the three login endpoints. Errors are returned as CODES (e.g. "OTP_INVALID"),
# not English sentences, so the frontend can show them in English / Hindi / Marathi.
from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.dependencies import get_current_user
from app.email_service import send_otp_email
from app.models import OtpCode, User
from app.schemas.auth import RequestOtpIn, TokenOut, UserOut, VerifyOtpIn
from app.security import (
    as_utc,
    create_access_token,
    generate_otp,
    hash_otp,
    utcnow,
    verify_otp_hash,
)

router = APIRouter(prefix="/api/auth", tags=["auth"])


def _error(status: int, code: str) -> HTTPException:
    return HTTPException(status_code=status, detail={"code": code})


# ---------------------------------------------------------------- 1) request OTP
@router.post("/request-otp")
def request_otp(body: RequestOtpIn, db: Session = Depends(get_db)):
    email = body.email
    now = utcnow()

    # Rate limit A: cooldown. One OTP per email every N seconds (stops button-mashing / spam).
    last = db.scalar(
        select(OtpCode)
        .where(OtpCode.email == email)
        .order_by(OtpCode.created_at.desc())
        .limit(1)
    )
    if last and (now - as_utc(last.created_at)).total_seconds() < settings.otp_resend_cooldown_seconds:
        raise _error(429, "OTP_COOLDOWN")

    # Rate limit B: hourly cap. Stops someone flooding one inbox.
    sent_last_hour = db.scalar(
        select(func.count())
        .select_from(OtpCode)
        .where(OtpCode.email == email, OtpCode.created_at >= now - timedelta(hours=1))
    )
    if sent_last_hour >= settings.otp_max_requests_per_hour:
        raise _error(429, "OTP_RATE_LIMIT")

    # Only the NEWEST code may work: retire any older unused codes for this email.
    db.execute(
        update(OtpCode)
        .where(OtpCode.email == email, OtpCode.used_at.is_(None))
        .values(used_at=now)
    )

    otp = generate_otp()
    row = OtpCode(
        email=email,
        code_hash=hash_otp(email, otp),  # we store the HASH, never the OTP itself
        expires_at=now + timedelta(minutes=settings.otp_expire_minutes),
        created_at=now,
    )
    db.add(row)
    db.commit()

    try:
        send_otp_email(email, otp)
    except Exception as exc:
        print(f"[email error] {exc!r}", flush=True)
        # Sending failed: remove the row so the user can retry immediately.
        db.delete(row)
        db.commit()
        raise _error(502, "EMAIL_SEND_FAILED")

    return {"status": "otp_sent", "expires_in_seconds": settings.otp_expire_minutes * 60}


# ---------------------------------------------------------------- 2) verify OTP
@router.post("/verify-otp", response_model=TokenOut)
def verify_otp(body: VerifyOtpIn, db: Session = Depends(get_db)):
    email = body.email
    now = utcnow()

    # Newest unused code for this email. with_for_update() locks the row so two
    # parallel guesses cannot both slip past the attempt counter.
    otp = db.scalar(
        select(OtpCode)
        .where(OtpCode.email == email, OtpCode.used_at.is_(None))
        .order_by(OtpCode.created_at.desc())
        .limit(1)
        .with_for_update()
    )
    if otp is None:
        raise _error(400, "OTP_NOT_FOUND")
    if as_utc(otp.expires_at) < now:
        raise _error(400, "OTP_EXPIRED")
    if otp.attempts >= settings.otp_max_attempts:
        raise _error(429, "OTP_TOO_MANY_ATTEMPTS")

    if not verify_otp_hash(email, body.code, otp.code_hash):
        otp.attempts += 1
        db.commit()  # save the failed attempt BEFORE raising the error
        raise _error(400, "OTP_INVALID")

    # Correct code: burn it so it can never be reused.
    otp.used_at = now

    # First login = account creation. Returning users are simply found.
    user = db.scalar(select(User).where(User.email == email))
    if user is None:
        user = User(email=email)
        db.add(user)
    db.commit()
    db.refresh(user)

    return TokenOut(access_token=create_access_token(user.id), user=user)


# ---------------------------------------------------------------- 3) who am I?
@router.get("/me", response_model=UserOut)
def me(current_user: User = Depends(get_current_user)):
    # The frontend calls this on page load to confirm the saved token is still valid.
    return current_user
