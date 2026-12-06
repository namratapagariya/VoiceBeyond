# Why: small endpoints that change ONE setting of the logged-in user.
from typing import Literal

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import User

router = APIRouter(prefix="/api/users", tags=["users"])


def _public(user: User) -> dict:
    # One place that decides what we send back about a user.
    return {"id": user.id, "email": user.email, "language": user.language, "path": user.path}


class LanguageUpdate(BaseModel):
    # Why Literal: anything else gets a 422 error, so the DB never holds junk.
    language: Literal["en", "hi", "mr"]


class PathUpdate(BaseModel):
    path: Literal["parent", "self"]


@router.patch("/me/language")
def update_language(
    body: LanguageUpdate,
    user: User = Depends(get_current_user),  # the "security guard" from 0.2
    db: Session = Depends(get_db),
):
    user.language = body.language
    db.add(user)
    db.commit()
    db.refresh(user)
    return _public(user)


@router.patch("/me/path")  # 0.4
def update_path(
    body: PathUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    user.path = body.path
    db.add(user)
    db.commit()
    db.refresh(user)
    return _public(user)