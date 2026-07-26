import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from mongomock_motor import AsyncMongoMockClient

import app.core.database as database
from app.services.seed import seed_initial_data


@pytest_asyncio.fixture
async def client():
    """An httpx client wired to the app with an in-memory Mongo mock + seed data."""
    mock = AsyncMongoMockClient()
    database.mongo.client = mock
    database.mongo.db = mock["admin_dashboard_test"]
    await seed_initial_data()

    from app.main import app

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c

    mock.close()
    database.mongo.client = None
    database.mongo.db = None


@pytest_asyncio.fixture
async def auth_headers(client):
    r = await client.post(
        "/api/auth/login",
        json={"email": "admin@example.com", "password": "admin123"},
    )
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}
