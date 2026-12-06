# Why: all "secret handling" in ONE file, so it is easy to explain and review:
#   1. make a random OTP   2. hash it   3. check it   4. create/read the JWT
import hashlib
import hmac
import secrets
from datetime import datetime, timedelta, timezone

import jwt  # PyJWT

from app.config import settings


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def as_utc(dt: datetime) -> datetime:
    """Some databases return naive datetimes; treat them as UTC so comparisons never crash."""
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


# ---------------- OTP ----------------
def generate_otp() -> str:
    # `secrets` is the cryptographically secure random generator (not `random`).
    return f"{secrets.randbelow(1_000_000):06d}"  # always 6 digits, e.g. "004821"


def _otp_key() -> bytes:
    # A separate key derived from the JWT secret, so one secret is never used raw for two jobs.
    return hashlib.sha256(b"otp-key:" + settings.jwt_secret.encode()).digest()


def hash_otp(email: str, otp: str) -> str:
    # HMAC = hash that needs a secret key. A 6-digit OTP has only 1,000,000 possibilities,
    # so a plain SHA-256 could be brute-forced instantly if the DB leaked.
    # With HMAC the attacker would also need our server secret, which is NOT in the database.
    # The email is included so the same OTP gives a different hash for different people.
    return hmac.new(_otp_key(), f"{email}:{otp}".encode(), hashlib.sha256).hexdigest()


def verify_otp_hash(email: str, otp: str, stored_hash: str) -> bool:
    # compare_digest takes the same time however many characters match (stops timing attacks).
    return hmac.compare_digest(hash_otp(email, otp), stored_hash)


# ---------------- JWT ----------------
def create_access_token(user_id: int) -> str:
    now = utcnow()
    payload = {
        "sub": str(user_id),  # "subject" = who this token belongs to
        "iat": now,           # issued at
        "exp": now + timedelta(minutes=settings.jwt_expire_minutes),  # expiry
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def decode_access_token(token: str) -> dict:
    # Raises jwt.PyJWTError if the signature is wrong, the token is expired, or it is malformed.
    return jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm])
