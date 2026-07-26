from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends

from app.api.deps import get_current_user
from app.core.database import get_database
from app.models.common import serialize_doc
from app.models.user import UserPublic

router = APIRouter(prefix="/stats", tags=["stats"])

# 4 legs x 2 sessions (morning + evening) = expected images per active horse per day.
IMAGES_PER_HORSE_PER_DAY = 8


@router.get("/overview")
async def overview(_: UserPublic = Depends(get_current_user)):
    db = get_database()
    today = datetime.now(timezone.utc).date().isoformat()
    week_ago = (datetime.now(timezone.utc).date() - timedelta(days=7)).isoformat()

    total_horses = await db.horses.count_documents({})
    active_horses = await db.horses.count_documents({"status": "active"})
    injured_horses = await db.horses.count_documents({"status": "injured"})

    total_images = await db.leg_images.count_documents({})
    images_today = await db.leg_images.count_documents({"captured_date": today})
    unreviewed = await db.leg_images.count_documents({"reviewed": False})
    expected_today = active_horses * IMAGES_PER_HORSE_PER_DAY
    coverage = round(100 * images_today / expected_today, 1) if expected_today else 0.0

    total_sessions = await db.training_sessions.count_documents({})
    sessions_week = await db.training_sessions.count_documents({"date": {"$gte": week_ago}})

    async def _breakdown(collection, field):
        cursor = collection.aggregate([{"$group": {"_id": f"${field}", "count": {"$sum": 1}}}])
        return {(row["_id"] or "unknown"): row["count"] async for row in cursor}

    by_leg = await _breakdown(db.leg_images, "leg")
    by_session = await _breakdown(db.leg_images, "session")
    horses_by_status = await _breakdown(db.horses, "status")
    training_by_intensity = await _breakdown(db.training_sessions, "intensity")

    return {
        "horses": {
            "total": total_horses,
            "active": active_horses,
            "injured": injured_horses,
            "by_status": horses_by_status,
        },
        "images": {
            "total": total_images,
            "today": images_today,
            "expected_today": expected_today,
            "coverage_pct": coverage,
            "unreviewed": unreviewed,
            "by_leg": by_leg,
            "by_session": by_session,
        },
        "training": {
            "total": total_sessions,
            "this_week": sessions_week,
            "by_intensity": training_by_intensity,
        },
    }


@router.get("/recent-images")
async def recent_images(limit: int = 8, _: UserPublic = Depends(get_current_user)):
    db = get_database()
    docs = (
        await db.leg_images.find({})
        .sort([("captured_date", -1), ("created_at", -1)])
        .limit(min(limit, 50))
        .to_list(length=limit)
    )
    return [serialize_doc(d) for d in docs]


@router.get("/daily-coverage")
async def daily_coverage(days: int = 7, _: UserPublic = Depends(get_current_user)):
    """Image counts per day for the last N days (for the trend chart)."""
    db = get_database()
    days = min(max(days, 1), 30)
    today = datetime.now(timezone.utc).date()
    dates = [(today - timedelta(days=i)).isoformat() for i in range(days - 1, -1, -1)]

    cursor = db.leg_images.aggregate([
        {"$match": {"captured_date": {"$in": dates}}},
        {"$group": {"_id": "$captured_date", "count": {"$sum": 1}}},
    ])
    counts = {row["_id"]: row["count"] async for row in cursor}
    active_horses = await db.horses.count_documents({"status": "active"})
    expected = active_horses * IMAGES_PER_HORSE_PER_DAY

    return [
        {"date": d, "count": counts.get(d, 0), "expected": expected}
        for d in dates
    ]
