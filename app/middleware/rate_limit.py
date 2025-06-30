from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse
import time
from collections import defaultdict

RATE_LIMIT = 30  # requests
RATE_PERIOD = 60  # seconds

# {user_id: [(timestamp1), (timestamp2), ...]}
user_requests = defaultdict(list)


class RateLimitMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # Extract user from JWT if available
        user = None
        auth = request.headers.get("authorization")
        if auth and auth.lower().startswith("bearer "):
            token = auth.split()[1]
            from app.core.security import decode_access_token
            payload = decode_access_token(token)
            if payload:
                user = payload.get("sub")
        # Use IP as fallback if not authenticated
        if not user:
            user = request.client.host
        now = time.time()
        # Clean up old requests
        user_requests[user] = [
            t for t in user_requests[user] if now - t < RATE_PERIOD
        ]
        if len(user_requests[user]) >= RATE_LIMIT:
            return JSONResponse(
                status_code=429,
                content={"detail": "Rate limit exceeded. Try again later."},
            )
        user_requests[user].append(now)
        response = await call_next(request)
        return response 