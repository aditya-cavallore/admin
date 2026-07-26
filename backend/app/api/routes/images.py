from datetime import datetime, timezone

from bson import ObjectId
from bson.errors import InvalidId
from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.api.deps import get_current_user, require_roles
from app.core.database import get_database
from app.models.common import serialize_doc
from app.models.leg_image import LegImageCreate, LegImagePublic, LegImageUpdate
from app.models.user import UserPublic, UserRole

router = APIRouter(prefix="/leg-images", tags=["leg-images"])

_editor = require_roles(UserRole.admin, UserRole.data_engineer, UserRole.developer)


def _oid(_id: str) -> ObjectId:
    try:
        return ObjectId(_id)
    except InvalidId:
        raise HTTPException(status_code=404, detail="Image not found")


async def _horse_name(horse_id: str) -> str:
    db = get_database()
    try:
        horse = await db.horses.find_one({"_id": ObjectId(horse_id)})
    except InvalidId:
        raise HTTPException(status_code=400, detail="Invalid horse_id")
    if horse is None:
        raise HTTPException(status_code=400, detail="Referenced horse does not exist")
    return horse.get("name", "")


@router.get("", response_model=list[LegImagePublic])
async def list_images(
    horse_id: str | None = Query(default=None),
    captured_date: str | None = Query(default=None),
    session: str | None = Query(default=None),
    leg: str | None = Query(default=None),
    reviewed: bool | None = Query(default=None),
    limit: int = Query(default=200, le=1000),
    _: UserPublic = Depends(get_current_user),
):
    db = get_database()
    query: dict = {}
    if horse_id:
        query["horse_id"] = horse_id
    if captured_date:
        query["captured_date"] = captured_date
    if session:
        query["session"] = session
    if leg:
        query["leg"] = leg
    if reviewed is not None:
        query["reviewed"] = reviewed
    docs = (
        await db.leg_images.find(query)
        .sort([("captured_date", -1), ("session", 1), ("leg", 1)])
        .limit(limit)
        .to_list(length=limit)
    )
    return [LegImagePublic(**serialize_doc(d)) for d in docs]


@router.post("", response_model=LegImagePublic, status_code=status.HTTP_201_CREATED)
async def create_image(payload: LegImageCreate, _: UserPublic = Depends(_editor)):
    db = get_database()
    doc = payload.model_dump()
    doc["session"] = payload.session.value
    doc["leg"] = payload.leg.value
    doc["horse_name"] = await _horse_name(payload.horse_id)
    doc["created_at"] = datetime.now(timezone.utc)
    result = await db.leg_images.insert_one(doc)
    created = await db.leg_images.find_one({"_id": result.inserted_id})
    return LegImagePublic(**serialize_doc(created))


@router.patch("/{image_id}", response_model=LegImagePublic)
async def update_image(
    image_id: str, payload: LegImageUpdate, _: UserPublic = Depends(_editor)
):
    db = get_database()
    updates = payload.model_dump(exclude_unset=True)
    for key in ("session", "leg"):
        if updates.get(key) is not None and hasattr(updates[key], "value"):
            updates[key] = updates[key].value
    updates = {k: v for k, v in updates.items() if v is not None}
    if updates:
        await db.leg_images.update_one({"_id": _oid(image_id)}, {"$set": updates})
    doc = await db.leg_images.find_one({"_id": _oid(image_id)})
    if doc is None:
        raise HTTPException(status_code=404, detail="Image not found")
    return LegImagePublic(**serialize_doc(doc))


@router.delete("/{image_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_image(image_id: str, _: UserPublic = Depends(_editor)):
    db = get_database()
    result = await db.leg_images.delete_one({"_id": _oid(image_id)})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Image not found")
