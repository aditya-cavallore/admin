from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm

from app.api.deps import get_current_user
from app.core.database import get_database
from app.core.security import create_access_token, verify_password
from app.models.common import serialize_doc
from app.models.user import LoginRequest, Token, UserPublic

router = APIRouter(prefix="/auth", tags=["auth"])


async def _authenticate(email: str, password: str) -> dict:
    db = get_database()
    doc = await db.users.find_one({"email": email.lower()})
    if doc is None or not verify_password(password, doc.get("hashed_password", "")):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
        )
    if not doc.get("is_active", True):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Inactive user")
    return doc


def _build_token(doc: dict) -> Token:
    user = serialize_doc(doc)
    user.pop("hashed_password", None)
    public = UserPublic(**user)
    token = create_access_token(subject=public.id, extra={"role": public.role})
    return Token(access_token=token, user=public)


@router.post("/login", response_model=Token)
async def login(payload: LoginRequest):
    doc = await _authenticate(payload.email.lower(), payload.password)
    await _touch_last_login(doc["_id"])
    return _build_token(doc)


@router.post("/token", response_model=Token)
async def login_oauth(form: OAuth2PasswordRequestForm = Depends()):
    """OAuth2-compatible endpoint (uses `username` field as email)."""
    doc = await _authenticate(form.username.lower(), form.password)
    await _touch_last_login(doc["_id"])
    return _build_token(doc)


@router.get("/me", response_model=UserPublic)
async def read_me(current: UserPublic = Depends(get_current_user)):
    return current


async def _touch_last_login(user_id) -> None:
    db = get_database()
    await db.users.update_one(
        {"_id": user_id},
        {"$set": {"last_login_at": datetime.now(timezone.utc)}},
    )
