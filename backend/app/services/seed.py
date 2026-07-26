"""Seed initial data on startup so the dashboard is usable out of the box.

Creates a superuser, a handful of horses, their training sessions, and a few
days of leg images (4 legs x morning/evening = 8 per horse per day).
"""
from datetime import datetime, timedelta, timezone

from app.core.config import settings
from app.core.database import get_database
from app.core.security import hash_password

LEGS = ["front_left", "front_right", "hind_left", "hind_right"]
SESSIONS = ["morning", "evening"]

HORSES = [
    {
        "name": "Thunderbolt", "breed": "Thoroughbred", "sex": "stallion",
        "birth_year": 2018, "owner": "Meadowbrook Stables", "barn": "Barn A",
        "discipline": "racing", "status": "active",
        "tags": ["flat", "elite"], "notes": "Prone to mild front-left swelling.",
    },
    {
        "name": "Willow", "breed": "Warmblood", "sex": "mare",
        "birth_year": 2016, "owner": "Meadowbrook Stables", "barn": "Barn A",
        "discipline": "dressage", "status": "active",
        "tags": ["dressage"], "notes": "",
    },
    {
        "name": "Comet", "breed": "Arabian", "sex": "gelding",
        "birth_year": 2019, "owner": "Highfield Equestrian", "barn": "Barn B",
        "discipline": "endurance", "status": "injured",
        "tags": ["endurance", "watch"], "notes": "Hind-right tendon under review.",
    },
    {
        "name": "Duchess", "breed": "Hanoverian", "sex": "mare",
        "birth_year": 2015, "owner": "Highfield Equestrian", "barn": "Barn B",
        "discipline": "showjumping", "status": "active",
        "tags": ["jumping"], "notes": "",
    },
]

TRAINING = [
    {"activity": "flatwork", "duration_min": 45, "intensity": "medium", "trainer": "A. Novak"},
    {"activity": "gallop", "duration_min": 30, "intensity": "high", "trainer": "A. Novak"},
    {"activity": "hack", "duration_min": 60, "intensity": "low", "trainer": "R. Singh"},
    {"activity": "rest", "duration_min": 0, "intensity": "low", "trainer": ""},
]


async def seed_initial_data() -> None:
    db = get_database()
    now = datetime.now(timezone.utc)

    if await db.users.count_documents({}) == 0:
        await db.users.insert_one({
            "email": settings.first_superuser_email.lower(),
            "full_name": "Platform Admin",
            "role": "admin",
            "is_active": True,
            "hashed_password": hash_password(settings.first_superuser_password),
            "created_at": now,
        })

    if await db.horses.count_documents({}) > 0:
        return  # Domain data already seeded.

    horse_ids: list[tuple[str, str, str]] = []  # (id, name, status)
    for h in HORSES:
        doc = {**h, "created_at": now, "updated_at": now}
        result = await db.horses.insert_one(doc)
        horse_ids.append((str(result.inserted_id), h["name"], h["status"]))

    # Seed 3 days of leg images for active horses, plus training sessions.
    today = datetime.now(timezone.utc).date()
    images: list[dict] = []
    sessions: list[dict] = []

    for idx, (hid, hname, status) in enumerate(horse_ids):
        for day_offset in range(3):
            day = (today - timedelta(days=day_offset)).isoformat()
            if status != "retired":
                for sess in SESSIONS:
                    for leg in LEGS:
                        images.append({
                            "horse_id": hid,
                            "horse_name": hname,
                            "captured_date": day,
                            "session": sess,
                            "leg": leg,
                            "image_url": f"https://picsum.photos/seed/{hname}-{day}-{sess}-{leg}/400/300",
                            "captured_by": "ingest-bot",
                            "reviewed": day_offset > 0,
                            "review_notes": "",
                            "created_at": now,
                        })
            t = TRAINING[(idx + day_offset) % len(TRAINING)]
            sessions.append({
                "horse_id": hid,
                "horse_name": hname,
                "date": (today - timedelta(days=day_offset)).isoformat(),
                **t,
                "notes": "",
                "created_at": now,
            })

    if images:
        await db.leg_images.insert_many(images)
    if sessions:
        await db.training_sessions.insert_many(sessions)
