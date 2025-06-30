import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app


@pytest.mark.asyncio
async def test_register_and_login():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        # Register
        reg_payload = {
            "username": "testuser",
            "password": "testpass",
            "role": "user",
            "tenant_id": 1,
            "organization_id": 1,
        }
        resp = await ac.post("/auth/register", json=reg_payload)
        assert resp.status_code == 200
        token = resp.json()["access_token"]
        assert token

        # Login
        login_payload = {"username": "testuser", "password": "testpass"}
        resp = await ac.post("/auth/login", json=login_payload)
        assert resp.status_code == 200
        token2 = resp.json()["access_token"]
        assert token2
