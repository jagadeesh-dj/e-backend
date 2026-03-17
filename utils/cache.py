import json
import redis.asyncio as redis
from typing import Any, Optional
from core.config import settings


class CacheManager:
    """Redis-based cache manager for the application"""
    
    def __init__(self):
        self.redis_client = None
        self.enabled = settings.ENVIRONMENT == "production"
    
    async def get_client(self):
        """Get or create Redis client"""
        if self.redis_client is None:
            self.redis_client = redis.from_url(
                settings.REDIS_URL,
                decode_responses=True
            )
        return self.redis_client
    
    async def get(self, key: str) -> Optional[Any]:
        """Get value from cache"""
        if not self.enabled:
            return None
            
        try:
            client = await self.get_client()
            value = await client.get(key)
            if value:
                return json.loads(value)
        except Exception:
            pass
        return None
    
    async def set(self, key: str, value: Any, ttl: int = None) -> bool:
        """Set value in cache"""
        if not self.enabled:
            return False
            
        try:
            client = await self.get_client()
            ttl = ttl or settings.CACHE_TTL
            await client.setex(
                key,
                ttl,
                json.dumps(value, default=str)
            )
            return True
        except Exception:
            return False
    
    async def delete(self, key: str) -> bool:
        """Delete key from cache"""
        if not self.enabled:
            return False
            
        try:
            client = await self.get_client()
            await client.delete(key)
            return True
        except Exception:
            return False
    
    async def delete_pattern(self, pattern: str) -> int:
        """Delete all keys matching pattern"""
        if not self.enabled:
            return 0
            
        try:
            client = await self.get_client()
            keys = await client.keys(pattern)
            if keys:
                return await client.delete(*keys)
        except Exception:
            pass
        return 0
    
    async def exists(self, key: str) -> bool:
        """Check if key exists in cache"""
        if not self.enabled:
            return False
            
        try:
            client = await self.get_client()
            return await client.exists(key) > 0
        except Exception:
            return False
    
    async def increment(self, key: str, amount: int = 1) -> int:
        """Increment a counter in cache"""
        if not self.enabled:
            return 0
            
        try:
            client = await self.get_client()
            return await client.incr(key, amount)
        except Exception:
            return 0
    
    async def close(self):
        """Close Redis connection"""
        if self.redis_client:
            await self.redis_client.close()


# Cache key patterns
class CacheKeys:
    PRODUCT_DETAIL = "product:{slug}"
    PRODUCT_LIST = "products:page:{page}:cat:{cat}:search:{search}"
    CATEGORY_TREE = "categories:tree"
    USER_CART = "cart:user:{user_id}"
    ORDER_DETAIL = "order:{order_id}"
    USER_SESSION = "session:{session_id}"


cache_manager = CacheManager()
