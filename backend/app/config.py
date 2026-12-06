# Why: a single typed object holding all settings.
# If a required variable is missing, the app fails at startup with a clear error.
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # --- database / web ---
    database_url: str
    frontend_origin: str = "http://localhost:5173"

    # --- JWT: the "stay logged in" token ---
    jwt_secret: str                      # required: signs tokens AND derives the OTP hashing key
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 60 * 24 * 7   # 7 days

    # --- OTP rules (security knobs live here, not buried in code) ---
    otp_expire_minutes: int = 5
    otp_max_attempts: int = 5
    otp_resend_cooldown_seconds: int = 60
    otp_max_requests_per_hour: int = 5

    # --- email (Gmail SMTP) ---
    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""
    smtp_from: str = ""
    dev_print_otp: bool = False          # dev only: print OTP in console if SMTP is not set

    model_config = SettingsConfigDict(env_file=".env")
        # EXPERT DECISION: what share of a module's items must be known to skip it.
    placement_known_ratio: float = 0.7
    # EXPERT DECISION: which modules each level is checked on.
    placement_modules_some: list[int] = [1, 2, 3]
    placement_modules_comfortable: list[int] = [1, 2, 3, 4, 5, 6]

settings = Settings()
