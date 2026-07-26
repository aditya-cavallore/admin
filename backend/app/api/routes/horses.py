from datetime import datetime, timezone

from bson import ObjectId
from bson.errors import InvalidId
from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.api.deps import get_current_user, require_roles
from app.core.database import get_database
from app.models.common import serialize_doc
from app.models.horse import HorseCreate, HorsePublic, HorseUpdate
from app.models.user import UserPublic, UserRole

router = APIRouter(prefix="/horses", tags=["horses"])

_editor = require_roles(UserRole.admin, UserRole.data_engineer, UserRole.developer)


def _oid(_id: str) -> ObjectId:
    try:
        return ObjectId(_id)
    except InvalidId:
        raise HTTPException(status_code=404, detail="Horse not found")


async def _with_image_count(doc: dict) -> dict:
    db = get_database()
    data = serialize_doc(doc)
    data["image_count"] = await db.leg_images.count_documents({"horse_id": data["id"]})
    return data


@router.get("", response_model=list[HorsePublic])
async def list_horses(
    q: str | None = Query(default=None),
    status_filter: str | None = Query(default=None, alias="status"),
    _: UserPublic = Depends(get_current_user),
):
    db = get_database()
    query: dict = {}
    if q:
        query["$or"] = [
            {"name": {"$regex": q, "$options": "i"}},
            {"owner": {"$regex": q, "$options": "i"}},
            {"barn": {"$regex": q, "$options": "i"}},
            {"tags": {"$regex": q, "$options": "i"}},
        ]
    if status_filter:
        query["status"] = status_filter
    docs = await db.horses.find(query).sort("name", 1).to_list(length=500)
    return [HorsePublic(**await _with_image_count(d)) for d in docs]


@router.post("", response_model=HorsePublic, status_code=status.HTTP_201_CREATED)
async def create_horse(payload: HorseCreate, _: UserPublic = Depends(_editor)):
    db = get_database()
    now = datetime.now(timezone.utc)
    doc = payload.model_dump()
    doc["status"] = payload.status.value
    doc["created_at"] = now
    doc["updated_at"] = now
    result = await db.horses.insert_one(doc)
    created = await db.horses.find_one({"_id": result.inserted_id})
    return HorsePublic(**await _with_image_count(created))


@router.get("/{horse_id}", response_model=HorsePublic)
async def get_horse(horse_id: str, _: UserPublic = Depends(get_current_user)):
    db = get_database()
    doc = await db.horses.find_one({"_id": _oid(horse_id)})
    if doc is None:
        raise HTTPException(status_code=404, detail="Horse not found")
    return HorsePublic(**await _with_image_count(doc))


@router.patch("/{horse_id}", response_model=HorsePublic)
async def update_horse(
    horse_id: str, payload: HorseUpdate, _: UserPublic = Depends(_editor)
):
    db = get_database()
    updates = payload.model_dump(exclude_unset=True)
    if updates.get("status") is not None:
        updates["status"] = (
            updates["status"].value
            if hasattr(updates["status"], "value")
            else updates["status"]
        )
    updates = {k: v for k, v in updates.items() if v is not None}
    if updates:
        updates["updated_at"] = datetime.now(timezone.utc)
        await db.horses.update_one({"_id": _oid(horse_id)}, {"$set": updates})
        # Keep the denormalized horse name on child records in sync.
        if "name" in updates:
            await db.leg_images.update_many(
                {"horse_id": horse_id}, {"$set": {"horse_name": updates["name"]}}
            )
            await db.training_sessions.update_many(
                {"horse_id": horse_id}, {"$set": {"horse_name": updates["name"]}}
            )
    doc = await db.horses.find_one({"_id": _oid(horse_id)})
    if doc is None:
        raise HTTPException(status_code=404, detail="Horse not found")
    return HorsePublic(**await _with_image_count(doc))


@router.delete("/{horse_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_horse(horse_id: str, _: UserPublic = Depends(_editor)):
    db = get_database()
    result = await db.horses.delete_one({"_id": _oid(horse_id)})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Horse not found")
    # Cascade delete associated images and training sessions.
    await db.leg_images.delete_many({"horse_id": horse_id})
    await db.training_sessions.delete_many({"horse_id": horse_id})
