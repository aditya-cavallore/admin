"""End-to-end API smoke test using an in-memory Mongo mock (no server needed)."""
import asyncio

from mongomock_motor import AsyncMongoMockClient

import app.core.database as database
from app.services.seed import seed_initial_data


async def main() -> None:
    # Patch the Mongo client with an in-memory mock.
    client = AsyncMongoMockClient()
    database.mongo.client = client
    database.mongo.db = client["admin_dashboard_test"]
    await seed_initial_data()

    from httpx import ASGITransport, AsyncClient

    # Import app after DB is wired so lifespan re-connect is skipped by us.
    from app.main import app

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        # Re-point DB (lifespan would overwrite with a real client attempt).
        database.mongo.client = client
        database.mongo.db = client["admin_dashboard_test"]

        r = await c.post("/api/auth/login", json={"email": "admin@example.com", "password": "admin123"})
        assert r.status_code == 200, r.text
        token = r.json()["access_token"]
        h = {"Authorization": f"Bearer {token}"}
        print("login OK, role:", r.json()["user"]["role"])

        r = await c.get("/api/stats/overview", headers=h)
        assert r.status_code == 200, r.text
        ov = r.json()
        print("overview:", ov["horses"]["total"], "horses,",
              ov["images"]["total"], "images,", ov["training"]["total"], "sessions")
        assert ov["horses"]["total"] == 4
        assert ov["images"]["total"] > 0

        r = await c.get("/api/horses", headers=h)
        assert r.status_code == 200, r.text
        horses = r.json()
        print("horses listed:", [x["name"] for x in horses])
        assert horses[0]["image_count"] > 0

        # Create a horse.
        r = await c.post("/api/horses", headers=h, json={"name": "Nova", "status": "active"})
        assert r.status_code == 201, r.text
        hid = r.json()["id"]
        print("created horse Nova:", hid)

        # Add a leg image for it.
        r = await c.post("/api/leg-images", headers=h, json={
            "horse_id": hid, "captured_date": "2026-07-26",
            "session": "morning", "leg": "front_left",
        })
        assert r.status_code == 201, r.text
        img_id = r.json()["id"]
        assert r.json()["horse_name"] == "Nova"
        print("added leg image, horse_name resolved:", r.json()["horse_name"])

        # Mark reviewed.
        r = await c.patch(f"/api/leg-images/{img_id}", headers=h, json={"reviewed": True})
        assert r.status_code == 200 and r.json()["reviewed"] is True

        # Log a training session.
        r = await c.post("/api/training-sessions", headers=h, json={
            "horse_id": hid, "date": "2026-07-26", "activity": "gallop",
            "duration_min": 30, "intensity": "high",
        })
        assert r.status_code == 201, r.text
        print("logged training:", r.json()["activity"], r.json()["intensity"])

        # Filter images by leg.
        r = await c.get("/api/leg-images", headers=h, params={"leg": "front_left"})
        assert r.status_code == 200 and all(i["leg"] == "front_left" for i in r.json())
        print("filtered images by leg front_left:", len(r.json()))

        # Unauthorized access is rejected.
        r = await c.get("/api/horses")
        assert r.status_code == 401
        print("unauthenticated request correctly rejected (401)")

        # Cascade delete.
        r = await c.delete(f"/api/horses/{hid}", headers=h)
        assert r.status_code == 204
        r = await c.get("/api/leg-images", headers=h, params={"horse_id": hid})
        assert r.json() == []
        print("cascade delete OK — images removed with horse")

    print("\nALL SMOKE TESTS PASSED ✅")


if __name__ == "__main__":
    asyncio.run(main())
