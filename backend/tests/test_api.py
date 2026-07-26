import pytest

pytestmark = pytest.mark.asyncio


async def test_login_bad_credentials(client):
    r = await client.post("/api/auth/login", json={"email": "admin@example.com", "password": "wrong"})
    assert r.status_code == 401


async def test_requires_auth(client):
    assert (await client.get("/api/horses")).status_code == 401
    assert (await client.get("/api/stats/overview")).status_code == 401


async def test_overview_seeded(client, auth_headers):
    r = await client.get("/api/stats/overview", headers=auth_headers)
    assert r.status_code == 200
    data = r.json()
    assert data["horses"]["total"] == 4
    # 4 horses x 8 images/day x 3 days = 96
    assert data["images"]["total"] == 96
    assert data["images"]["expected_today"] == data["horses"]["active"] * 8


async def test_horse_crud_and_cascade(client, auth_headers):
    # Create
    r = await client.post("/api/horses", headers=auth_headers, json={"name": "Nova", "status": "active"})
    assert r.status_code == 201
    hid = r.json()["id"]

    # Add image -> horse_name is denormalized
    r = await client.post("/api/leg-images", headers=auth_headers, json={
        "horse_id": hid, "captured_date": "2026-07-26", "session": "morning", "leg": "front_left",
    })
    assert r.status_code == 201
    assert r.json()["horse_name"] == "Nova"

    # Renaming horse propagates to images
    r = await client.patch(f"/api/horses/{hid}", headers=auth_headers, json={"name": "Nova II"})
    assert r.status_code == 200
    imgs = (await client.get("/api/leg-images", headers=auth_headers, params={"horse_id": hid})).json()
    assert imgs and imgs[0]["horse_name"] == "Nova II"

    # Delete cascades
    assert (await client.delete(f"/api/horses/{hid}", headers=auth_headers)).status_code == 204
    imgs = (await client.get("/api/leg-images", headers=auth_headers, params={"horse_id": hid})).json()
    assert imgs == []


async def test_image_bad_horse_ref(client, auth_headers):
    r = await client.post("/api/leg-images", headers=auth_headers, json={
        "horse_id": "507f1f77bcf86cd799439011", "captured_date": "2026-07-26",
        "session": "morning", "leg": "front_left",
    })
    assert r.status_code == 400


async def test_image_filters(client, auth_headers):
    r = await client.get("/api/leg-images", headers=auth_headers, params={"leg": "hind_right"})
    assert r.status_code == 200
    assert all(i["leg"] == "hind_right" for i in r.json())


async def test_training_crud(client, auth_headers):
    horses = (await client.get("/api/horses", headers=auth_headers)).json()
    hid = horses[0]["id"]
    r = await client.post("/api/training-sessions", headers=auth_headers, json={
        "horse_id": hid, "date": "2026-07-26", "activity": "gallop",
        "duration_min": 30, "intensity": "high",
    })
    assert r.status_code == 201
    sid = r.json()["id"]
    assert r.json()["horse_name"] == horses[0]["name"]
    assert (await client.delete(f"/api/training-sessions/{sid}", headers=auth_headers)).status_code == 204
