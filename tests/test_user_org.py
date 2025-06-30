import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app


@pytest.mark.asyncio
async def test_user_and_org_crud():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        # Register and login to get token
        reg_payload = {
            "username": "cruduser",
            "password": "crudpass",
            "role": "admin",
            "tenant_id": 1,
            "organization_id": 1,
        }
        resp = await ac.post("/auth/register", json=reg_payload)
        token = resp.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # Create organization
        org_payload = {"name": "TestOrg"}
        resp = await ac.post("/organizations/", json=org_payload, headers=headers)
        assert resp.status_code == 200
        org_id = resp.json()["id"]

        # List organizations
        resp = await ac.get("/organizations/", headers=headers)
        assert resp.status_code == 200
        assert any(org["id"] == org_id for org in resp.json())

        # Create user
        user_payload = {
            "username": "anotheruser",
            "password": "pass2",
            "role": "user",
            "organization_id": org_id,
        }
        resp = await ac.post("/users/", json=user_payload, headers=headers)
        assert resp.status_code == 200
        user_id = resp.json()["id"]

        # List users
        resp = await ac.get("/users/", headers=headers)
        assert resp.status_code == 200
        assert any(u["id"] == user_id for u in resp.json())

        # Update user
        update_payload = {
            "username": "updateduser",
            "password": "newpass",
            "role": "user",
            "organization_id": org_id,
        }
        resp = await ac.put(f"/users/{user_id}", json=update_payload, headers=headers)
        assert resp.status_code == 200
        assert resp.json()["username"] == "updateduser"

        # Delete user
        resp = await ac.delete(f"/users/{user_id}", headers=headers)
        assert resp.status_code == 204

        # Delete organization
        resp = await ac.delete(f"/organizations/{org_id}", headers=headers)
        assert resp.status_code == 204
