import time
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse
from core.config import settings
import redis.asyncio as redis


class RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, redis_client=None):
        super().__init__(app)
        self.redis_client = redis_client
        self.rate_limit = settings.RATE_LIMIT_PER_MINUTE
        self.enabled = settings.ENVIRONMENT == "production"
    
    async def dispatch(self, request: Request, call_next):
        if not self.enabled:
            return await call_next(request)
        
        # Get client identifier
        client_ip = request.client.host if request.client else "unknown"
        
        # Create rate limit key
        rate_limit_key = f"rate_limit:{client_ip}:{int(time.time() // 60)}"
        
        try:
            if self.redis_client:
                # Use Redis for distributed rate limiting
                current_count = await self.redis_client.get(rate_limit_key)
                current_count = int(current_count) if current_count else 0
                
                if current_count >= self.rate_limit:
                    return JSONResponse(
                        status_code=429,
                        content={
                            "detail": "Too many requests. Please try again later.",
                            "retry_after": 60
                        }
                    )
                
                await self.redis_client.incr(rate_limit_key)
                if current_count == 0:
                    await self.redis_client.expire(rate_limit_key, 60)
            else:
                # In-memory rate limiting (not recommended for production)
                pass
                
        except Exception:
            # If Redis fails, allow the request
            pass
        
        response = await call_next(request)
        return response
