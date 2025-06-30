import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app


@pytest.mark.asyncio
async def test_user_service_webhook():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        payload = {"event_type": "user.created", "user_id": "testuser"}
        resp = await ac.post("/webhooks/user-service", json=payload)
        assert resp.status_code == 202
        assert resp.json()["status"] == "accepted"


@pytest.mark.asyncio
async def test_payment_service_webhook():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        payload = {"event_type": "payment.succeeded", "customer_id": "cust_67890"}
        resp = await ac.post("/webhooks/payment-service", json=payload)
        assert resp.status_code == 202
        assert resp.json()["status"] == "accepted"
