from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import HTTPException
from dotenv import load_dotenv
from app.api.auth import router as auth_router
from app.api.organization import router as organization_router
from app.api.user import router as user_router
from app.api.integration import router as integration_router
from app.api.webhook import router as webhook_router
from app.middleware.rate_limit import RateLimitMiddleware

import utils.transport
import utils.session
load_dotenv()

app = FastAPI(title="Multi-Tenant SaaS Platform")
app.add_middleware(RateLimitMiddleware)

app.include_router(auth_router)
app.include_router(organization_router)
app.include_router(user_router)
app.include_router(integration_router)
app.include_router(webhook_router)


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail},
    )


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error", "error": str(exc)},
    )


@app.get("/health")
def health_check():
    return {"status": "ok"}
