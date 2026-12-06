# Why: importing every model here means Alembic "sees" them all.
# Forget a line here and `alembic --autogenerate` produces an empty migration.
from app.models.base import Base  # noqa: F401
from app.models.user import User  # noqa: F401
from app.models.otp_code import OtpCode  # noqa: F401
from app.models.parent_profile import ParentProfile  # noqa: F401
from app.models.child import Child  # noqa: F401
from app.models.placement_item import PlacementItem  # noqa: F401
from app.models.placement_answer import PlacementAnswer  # noqa: F401