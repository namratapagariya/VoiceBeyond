# Why: importing every model here means Alembic "sees" them all.
# Whenever you add a new model file later, add one line here.
from app.models.base import Base  # noqa: F401
from app.models.user import User  # noqa: F401
from app.models.otp_code import OtpCode  # noqa: F401
