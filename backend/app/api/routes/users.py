from datetime import datetime, timezone

from bson import ObjectId
from bson.errors import InvalidId
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pymongo.errors import DuplicateKeyError

from app.api.deps import get_current_user, require_roles
from app.core.database import get_database
from app.core.security import hash_password
from app.models.common import serialize_doc
from app.models.user import UserCreate, UserPublic, UserRole, UserUpdate

router = APIRouter(prefix="/users", tags=["users"])


def _oid(user_id: str) -> ObjectId:
    try:
        return ObjectId(user_id)
    except InvalidId:
        raise HTTPException(status_code=404, detail="User not found")


@router.get("", response_model=list[UserPublic])
async def list_users(
    q: str | None = Query(default=None),
    _: UserPublic = Depends(get_current_user),
):
    db = get_database()
    query: dict = {}
    if q:
        query = {"$or": [
            {"email": {"$regex": q, "$options": "i"}},
            {"full_name": {"$regex": q, "$options": "i"}},
        ]}
    docs = await db.users.find(query).sort("created_at", -1).to_list(length=500)
    return [UserPublic(**_clean(serialize_doc(d))) for d in docs]


@router.post("", response_model=UserPublic, status_code=status.HTTP_201_CREATED)
async def create_user(
    payload: UserCreate,
    _: UserPublic = Depends(require_roles(UserRole.admin)),
):
    db = get_database()
    now = datetime.now(timezone.utc)
    doc = {
        "email": payload.email.lower(),
        "full_name": payload.full_name,
        "role": payload.role.value,
        "is_active": payload.is_active,
        "hashed_password": hash_password(payload.password),
        "created_at": now,
    }
    try:
        result = await db.users.insert_one(doc)
    except DuplicateKeyError:
        raise HTTPException(status_code=409, detail="Email already registered")
    created = await db.users.find_one({"_id": result.inserted_id})
    return UserPublic(**_clean(serialize_doc(created)))


@router.get("/{user_id}", response_model=UserPublic)
async def get_user(user_id: str, _: UserPublic = Depends(get_current_user)):
    db = get_database()
    doc = await db.users.find_one({"_id": _oid(user_id)})
    if doc is None:
        raise HTTPException(status_code=404, detail="User not found")
    return UserPublic(**_clean(serialize_doc(doc)))


@router.patch("/{user_id}", response_model=UserPublic)
async def update_user(
    user_id: str,
    payload: UserUpdate,
    _: UserPublic = Depends(require_roles(UserRole.admin)),
):
    db = get_database()
    updates: dict = {}
    data = payload.model_dump(exclude_unset=True)
    if "password" in data and data["password"]:
        updates["hashed_password"] = hash_password(data.pop("password"))
    data.pop("password", None)
    if "role" in data and data["role"] is not None:
        updates["role"] = data.pop("role").value if hasattr(data["role"], "value") else data.pop("role")
    updates.update({k: v for k, v in data.items() if v is not None})
    if updates:
        await db.users.update_one({"_id": _oid(user_id)}, {"$set": updates})
    doc = await db.users.find_one({"_id": _oid(user_id)})
    if doc is None:
        raise HTTPException(status_code=404, detail="User not found")
    return UserPublic(**_clean(serialize_doc(doc)))


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: str,
    current: UserPublic = Depends(require_roles(UserRole.admin)),
):
    if current.id == user_id:
        raise HTTPException(status_code=400, detail="You cannot delete your own account")
    db = get_database()
    result = await db.users.delete_one({"_id": _oid(user_id)})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="User not found")


def _clean(user: dict) -> dict:
    user.pop("hashed_password", None)
    return user
