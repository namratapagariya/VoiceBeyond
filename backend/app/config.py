# Why: a single typed object holding all settings.
# If a required variable is missing, the app fails at startup with a clear error,
# instead of failing mysteriously later.
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str
    frontend_origin: str = "http://localhost:5173"

    # Tells pydantic to read values from the .env file
    model_config = SettingsConfigDict(env_file=".env")


settings = Settings()
