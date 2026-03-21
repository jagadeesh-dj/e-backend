from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from modules.auth.models import RefreshToken
from datetime import datetime


class RefreshTokenRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_uid(self, uid: str) -> RefreshToken | None:
        result = await self.db.execute(
            select(RefreshToken).where(RefreshToken.uid == uid)
        )
        return result.scalar_one_or_none()

    async def create(self, user_id: int, token_hash: str, device_info: str, ip_address: str, expires_at: datetime) -> RefreshToken:
        refresh_token = RefreshToken(
            user_id=user_id,
            token_hash=token_hash,
            device_info=device_info,
            ip_address=ip_address,
            expires_at=expires_at
        )
        self.db.add(refresh_token)
        await self.db.flush()
        return refresh_token

    async def get_valid_token(self, token_hash: str) -> RefreshToken | None:
        result = await self.db.execute(
            select(RefreshToken).where(
                and_(
                    RefreshToken.token_hash == token_hash,
                    RefreshToken.revoked_at.is_(None),
                    RefreshToken.expires_at > datetime.utcnow()
                )
            )
        )
        return result.scalar_one_or_none()

    async def revoke(self, token_hash: str) -> None:
        token = await self.get_valid_token(token_hash)
        if token:
            token.revoked_at = datetime.utcnow()
            await self.db.flush()