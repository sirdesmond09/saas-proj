import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app


@pytest.mark.asyncio
async def test_user_service_integration():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        # Use a known user_id from the mock json data
        user_id = "ext_user_12345"
        resp = await ac.get(f"/integrations/user-service/{user_id}")
        assert resp.status_code == 200
        assert resp.json()["status"] == "success"

        # Unknown user_id should return 404
        resp = await ac.get("/integrations/user-service/unknown_id")
        assert resp.status_code == 404


@pytest.mark.asyncio
async def test_payment_service_integration():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        # Use a known customer_id from the mock json data
        customer_id = "cust_67890"
        resp = await ac.get(f"/integrations/payment-service/{customer_id}")
        assert resp.status_code == 200
        assert resp.json()["status"] == "success"

        # Unknown customer_id should return 404
        resp = await ac.get("/integrations/payment-service/unknown_id")
        assert resp.status_code == 404
