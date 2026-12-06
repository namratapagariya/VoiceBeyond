# Why: schemas describe what JSON the API accepts and returns.
# FastAPI rejects bad input automatically before our code runs.
from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class RequestOtpIn(BaseModel):
    email: EmailStr

    @field_validator("email")
    @classmethod
    def lowercase_email(cls, v: str) -> str:
        return v.strip().lower()  # "A@x.com" and "a@x.com" must be the same account


class VerifyOtpIn(BaseModel):
    email: EmailStr
    code: str = Field(pattern=r"^\d{6}$")  # exactly 6 digits

    @field_validator("email")
    @classmethod
    def lowercase_email(cls, v: str) -> str:
        return v.strip().lower()


class UserOut(BaseModel):
    # Only the fields the frontend may see (never anything internal).
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: str
    language: str
    path: str | None


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut
