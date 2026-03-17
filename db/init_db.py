from datetime import datetime
import asyncio
from sqlalchemy.ext.asyncio import create_async_engine
from db.base import Base
from core.config import settings


async def init_database():
    """Initialize database with all tables"""
    engine = create_async_engine(settings.DATABASE_URL, echo=True)
    
    async with engine.begin() as conn:
        # Create all tables
        await conn.run_sync(Base.metadata.create_all)
    
    await engine.dispose()
    print("Database initialized successfully!")


if __name__ == "__main__":
    asyncio.run(init_database())
