from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.utils.mock_external import load_mock_response
import json
import os

router = APIRouter(prefix="/integrations", tags=["integrations"])


class UserServiceRequest(BaseModel):
    user_id: str


class UserServiceResponse(BaseModel):
    status: str
    data: dict | None = None
    error_code: str | None = None
    message: str | None = None
    timestamp: str | None = None


@router.get("/user-service/{user_id}", response_model=UserServiceResponse)
async def get_user_from_user_service(user_id: str):
    if not (5 <= len(user_id) <= 32):
        raise HTTPException(status_code=422, detail="user_id length invalid")
    resp = load_mock_response("user_service", "get_user", "success_response")
    if resp and resp["data"]["user_id"] == user_id:
        return resp
    # Simulate error if not found
    error_resp = load_mock_response("user_service", "get_user", "error_response")
    if error_resp:
        raise HTTPException(status_code=404, detail=error_resp["message"])
    raise HTTPException(status_code=500, detail="Unknown integration error")


class PaymentServiceResponse(BaseModel):
    status: str
    data: dict | None = None


@router.get("/payment-service/{customer_id}", response_model=PaymentServiceResponse)
async def get_payment_subscription(customer_id: str):
    if not (5 <= len(customer_id) <= 32):
        raise HTTPException(status_code=422, detail="customer_id length invalid")
    resp = load_mock_response("payment_service", "get_subscription", "success_response")
    if resp and resp["data"]["customer_id"] == customer_id:
        return resp
    raise HTTPException(status_code=404, detail="Subscription not found for customer")


PLATFORM_DATA_PATH = os.path.join(
    os.path.dirname(__file__), "../../data/platform_data.json"
)
INTEGRATION_CONFIG_PATH = os.path.join(
    os.path.dirname(__file__), "../../data/integration_config.json"
)


def load_platform_data():
    with open(PLATFORM_DATA_PATH, "r") as f:
        return json.load(f)


def load_integration_config():
    with open(INTEGRATION_CONFIG_PATH, "r") as f:
        return json.load(f)


class SyncResponse(BaseModel):
    status: str
    service: str
    details: dict | None = None


@router.post("/sync/{service}", response_model=SyncResponse)
async def sync_service(service: str):
    # Simulate a sync by loading mock data
    platform_data = load_platform_data()
    if service not in ["user_service", "payment_service"]:
        raise HTTPException(status_code=404, detail="Service not found")
    # For demo, just return the relevant section
    details = platform_data.get("organizations", [])
    return SyncResponse(
        status="success", service=service, details={"organizations": details}
    )


class HealthResponse(BaseModel):
    status: str
    integrations: dict


@router.get("/health", response_model=HealthResponse)
async def integration_health():
    config = load_integration_config()
    platform_data = load_platform_data()
    integrations = {}
    for org in platform_data.get("organizations", []):
        for key, val in org.get("external_integrations", {}).items():
            if key in ["user_service", "payment_service"]:
                integrations[key] = {
                    "enabled": val.get("enabled"),
                    "last_sync": val.get("last_sync"),
                }
    return HealthResponse(status="ok", integrations=integrations)
