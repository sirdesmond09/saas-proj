from fastapi import APIRouter, BackgroundTasks, Request
from starlette.status import HTTP_202_ACCEPTED
import asyncio
import logging


router = APIRouter(prefix="/webhooks", tags=["webhooks"])


logger = logging.getLogger("webhook")


async def process_event(event_type: str, payload: dict, retries: int = 3):
    for attempt in range(1, retries + 1):
        try:
            # Simulate processing delay
            await asyncio.sleep(0.1)
            logger.info(f"Processed {event_type} event: {payload}")
            return
        except Exception as e:
            logger.error(f"Error processing {event_type}: {e}")
            if attempt == retries:
                logger.error(f"Failed after {retries} attempts: {payload}")
            else:
                await asyncio.sleep(0.2 * attempt)


@router.post("/user-service", status_code=HTTP_202_ACCEPTED)
async def user_service_webhook(
    request: Request, background_tasks: BackgroundTasks
):
    payload = await request.json()
    event_type = payload.get("event_type", "user.unknown")
    background_tasks.add_task(process_event, event_type, payload)
    return {"status": "accepted"}


@router.post("/payment-service", status_code=HTTP_202_ACCEPTED)
async def payment_service_webhook(
    request: Request, background_tasks: BackgroundTasks
):
    payload = await request.json()
    event_type = payload.get("event_type", "payment.unknown")
    background_tasks.add_task(process_event, event_type, payload)
    return {"status": "accepted"}


