# Why: all onboarding endpoints in one file. Every query is filtered by the
# logged-in user's id, so nobody can read or change another parent's data.
from datetime import datetime, timezone
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.config import settings
from app.constants import AGE_GROUPS, KNOWLEDGE_LEVELS
from app.database import get_db
from app.dependencies import get_current_user
from app.models import Child, ParentProfile, PlacementAnswer, PlacementItem, User
from app.services.placement import compute_start_module

router = APIRouter(prefix="/api/onboarding", tags=["onboarding"])


# ---------- request shapes ----------
class LevelIn(BaseModel):
    level: Literal["beginner", "some", "comfortable"]


class AnswerIn(BaseModel):
    item_id: int
    knows: bool


class PlacementIn(BaseModel):
    answers: list[AnswerIn]


class ChildIn(BaseModel):
    age_group: str
    age_years: int | None = Field(default=None, ge=0, le=12)


# ---------- helpers ----------
def _err(status: int, code: str) -> HTTPException:
    # Same shape as the auth errors: the frontend translates the CODE.
    return HTTPException(status_code=status, detail={"code": code})


def _profile(db: Session, user: User) -> ParentProfile | None:
    return db.scalar(select(ParentProfile).where(ParentProfile.user_id == user.id))


def _profile_or_create(db: Session, user: User) -> ParentProfile:
    profile = _profile(db, user)
    if profile is None:
        profile = ParentProfile(user_id=user.id)
        db.add(profile)
        db.flush()  # gives it an id without finishing the transaction
    return profile


def _scope(level: str | None) -> list[int]:
    if level == "some":
        return settings.placement_modules_some
    if level == "comfortable":
        return settings.placement_modules_comfortable
    return []


def _items_for(db: Session, level: str | None) -> list[PlacementItem]:
    scope = _scope(level)
    if not scope:
        return []
    return list(
        db.scalars(
            select(PlacementItem)
            .where(
                PlacementItem.review_status == "approved",  # expert gate
                PlacementItem.module_number.in_(scope),
            )
            .order_by(PlacementItem.module_number, PlacementItem.sort_order)
        )
    )


def _snapshot(db: Session, user: User) -> dict:
    profile = _profile(db, user)
    children = db.scalars(
        select(Child).where(Child.user_id == user.id).order_by(Child.id)
    ).all()
    return {
        "level": profile.knowledge_level if profile else None,
        "start_module": profile.start_module if profile else 0,
        "completed": bool(profile and profile.onboarding_completed_at),
        "children": [
            {"id": c.id, "age_group": c.age_group, "age_years": c.age_years} for c in children
        ],
        # Sent to the frontend so the screens never hard-code these lists.
        "options": {
            "levels": list(KNOWLEDGE_LEVELS),
            "age_groups": [{"code": k, "min": v[0], "max": v[1]} for k, v in AGE_GROUPS.items()],
        },
    }


# ---------- endpoints ----------
@router.get("/me")
def get_onboarding(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return _snapshot(db, user)


@router.put("/level")
def set_level(body: LevelIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = _profile_or_create(db, user)
    if profile.knowledge_level != body.level:
        profile.knowledge_level = body.level
        profile.start_module = 0               # recomputed after the placement check
        profile.onboarding_completed_at = None  # changed level -> confirm again
    db.commit()
    return _snapshot(db, user)


@router.get("/placement")
def get_placement(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = _profile(db, user)
    items = _items_for(db, profile.knowledge_level if profile else None)
    ids = [i.id for i in items]
    saved = {
        a.item_id: a.knows
        for a in db.scalars(
            select(PlacementAnswer).where(
                PlacementAnswer.user_id == user.id, PlacementAnswer.item_id.in_(ids)
            )
        )
    }
    return {
        "items": [
            {"id": i.id, "item_key": i.item_key, "module_number": i.module_number,
             "knows": saved.get(i.id)}  # None = not answered yet
            for i in items
        ]
    }


@router.post("/placement")
def submit_placement(
    body: PlacementIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    profile = _profile(db, user)
    if profile is None or profile.knowledge_level in (None, "beginner"):
        raise _err(400, "ONBOARDING_INCOMPLETE")

    items = _items_for(db, profile.knowledge_level)
    valid_ids = {i.id for i in items}

    # Upsert: update the existing answer or insert a new one.
    for a in body.answers:
        if a.item_id not in valid_ids:
            continue  # ignore ids that are unknown or not approved
        row = db.scalar(
            select(PlacementAnswer).where(
                PlacementAnswer.user_id == user.id, PlacementAnswer.item_id == a.item_id
            )
        )
        if row is None:
            db.add(PlacementAnswer(user_id=user.id, item_id=a.item_id, knows=a.knows))
        else:
            row.knows = a.knows
    db.flush()

    # Count known / total per module, then ask the pure function.
    answers = {
        a.item_id: a.knows
        for a in db.scalars(select(PlacementAnswer).where(PlacementAnswer.user_id == user.id))
    }
    per_module: dict[int, tuple[int, int]] = {}
    for i in items:
        known, total = per_module.get(i.module_number, (0, 0))
        per_module[i.module_number] = (known + (1 if answers.get(i.id) else 0), total + 1)

    profile.start_module = compute_start_module(
        profile.knowledge_level,
        _scope(profile.knowledge_level),
        per_module,
        settings.placement_known_ratio,
    )
    db.commit()
    return {"start_module": profile.start_module}


@router.post("/children")
def add_child(body: ChildIn, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    bounds = AGE_GROUPS.get(body.age_group)
    if bounds is None:
        raise _err(422, "INVALID_AGE")
    if body.age_years is not None and not (bounds[0] <= body.age_years <= bounds[1]):
        raise _err(422, "INVALID_AGE")  # e.g. group 0-3 with age 9

    db.add(Child(user_id=user.id, age_group=body.age_group, age_years=body.age_years))
    db.commit()
    return _snapshot(db, user)


@router.delete("/children/{child_id}")
def delete_child(
    child_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    # Filter by BOTH ids: never trust the id in the URL on its own.
    child = db.scalar(select(Child).where(Child.id == child_id, Child.user_id == user.id))
    if child is None:
        raise _err(404, "CHILD_NOT_FOUND")
    db.delete(child)
    db.commit()
    return _snapshot(db, user)


@router.post("/complete")
def complete(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = _profile(db, user)
    if profile is None or profile.knowledge_level is None:
        raise _err(400, "ONBOARDING_INCOMPLETE")

    has_child = db.scalar(select(func.count()).select_from(Child).where(Child.user_id == user.id))
    if not has_child:
        raise _err(400, "ONBOARDING_INCOMPLETE")

    # Non-beginners must have answered every approved item in their scope.
    items = _items_for(db, profile.knowledge_level)
    if items:
        answered = db.scalar(
            select(func.count())
            .select_from(PlacementAnswer)
            .where(
                PlacementAnswer.user_id == user.id,
                PlacementAnswer.item_id.in_([i.id for i in items]),
            )
        )
        if answered < len(items):
            raise _err(400, "ONBOARDING_INCOMPLETE")

    profile.onboarding_completed_at = datetime.now(timezone.utc)
    db.commit()
    return _snapshot(db, user)