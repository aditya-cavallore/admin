from datetime import datetime, timezone

from bson import ObjectId
from bson.errors import InvalidId
from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.api.deps import get_current_user, require_roles
from app.core.database import get_database
from app.models.common import serialize_doc
from app.models.training import TrainingCreate, TrainingPublic, TrainingUpdate
from app.models.user import UserPublic, UserRole

router = APIRouter(prefix="/training-sessions", tags=["training"])

_editor = require_roles(UserRole.admin, UserRole.data_engineer, UserRole.developer)


def _oid(_id: str) -> ObjectId:
    try:
        return ObjectId(_id)
    except InvalidId:
        raise HTTPException(status_code=404, detail="Training session not found")


async def _horse_name(horse_id: str) -> str:
    db = get_database()
    try:
        horse = await db.horses.find_one({"_id": ObjectId(horse_id)})
    except InvalidId:
        raise HTTPException(status_code=400, detail="Invalid horse_id")
    if horse is None:
        raise HTTPException(status_code=400, detail="Referenced horse does not exist")
    return horse.get("name", "")


@router.get("", response_model=list[TrainingPublic])
async def list_sessions(
    horse_id: str | None = Query(default=None),
    intensity: str | None = Query(default=None),
    limit: int = Query(default=200, le=1000),
    _: UserPublic = Depends(get_current_user),
):
    db = get_database()
    query: dict = {}
    if horse_id:
        query["horse_id"] = horse_id
    if intensity:
        query["intensity"] = intensity
    docs = (
        await db.training_sessions.find(query)
        .sort("date", -1)
        .limit(limit)
        .to_list(length=limit)
    )
    return [TrainingPublic(**serialize_doc(d)) for d in docs]


@router.post("", response_model=TrainingPublic, status_code=status.HTTP_201_CREATED)
async def create_session(payload: TrainingCreate, _: UserPublic = Depends(_editor)):
    db = get_database()
    doc = payload.model_dump()
    doc["intensity"] = payload.intensity.value
    doc["horse_name"] = await _horse_name(payload.horse_id)
    doc["created_at"] = datetime.now(timezone.utc)
    result = await db.training_sessions.insert_one(doc)
    created = await db.training_sessions.find_one({"_id": result.inserted_id})
    return TrainingPublic(**serialize_doc(created))


@router.patch("/{session_id}", response_model=TrainingPublic)
async def update_session(
    session_id: str, payload: TrainingUpdate, _: UserPublic = Depends(_editor)
):
    db = get_database()
    updates = payload.model_dump(exclude_unset=True)
    if updates.get("intensity") is not None and hasattr(updates["intensity"], "value"):
        updates["intensity"] = updates["intensity"].value
    updates = {k: v for k, v in updates.items() if v is not None}
    if updates:
        await db.training_sessions.update_one({"_id": _oid(session_id)}, {"$set": updates})
    doc = await db.training_sessions.find_one({"_id": _oid(session_id)})
    if doc is None:
        raise HTTPException(status_code=404, detail="Training session not found")
    return TrainingPublic(**serialize_doc(doc))


@router.delete("/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_session(session_id: str, _: UserPublic = Depends(_editor)):
    db = get_database()
    result = await db.training_sessions.delete_one({"_id": _oid(session_id)})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Training session not found")
