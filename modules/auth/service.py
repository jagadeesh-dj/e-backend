from datetime import datetime, timedelta, timezone
from jose import jwt, JWTError
import bcrypt
from sqlalchemy.ext.asyncio import AsyncSession
from core.config import settings
from core.exceptions import UnauthorizedException, NotFoundException
from modules.users.repository import UserRepository
from modules.auth.repository import RefreshTokenRepository
import uuid
import hashlib


class AuthService:
    def __init__(self, db: AsyncSession):
        self.user_repo = UserRepository(db)
        self.token_repo = RefreshTokenRepository(db)

    def verify_password(self, plain: str, hashed: str) -> bool:
        try:
            return bcrypt.checkpw(plain.encode('utf-8'), hashed.encode('utf-8'))
        except Exception:
            return False

    def hash_password(self, password: str) -> str:
        salt = bcrypt.gensalt(rounds=12)
        return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')

    def create_access_token(self, user_id: int, role: str) -> str:
        expire = datetime.now(timezone.utc) + timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        )
        payload = {
            "sub": str(user_id),
            "role": role,
            "exp": expire,
            "type": "access",
        }
        return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

    def create_refresh_token(self) -> tuple[str, str]:
        raw_token = str(uuid.uuid4())
        token_hash = hashlib.sha256(raw_token.encode()).hexdigest()
        return raw_token, token_hash

    async def login(self, email: str, password: str, device_info: str, ip: str):
        user = await self.user_repo.get_by_email(email)
        if not user or not self.verify_password(password, user.hashed_password):
            raise UnauthorizedException("Invalid credentials")
        if not user.is_active:
            raise UnauthorizedException("Account is disabled")

        access_token = self.create_access_token(user.id, user.role)
        raw_refresh, refresh_hash = self.create_refresh_token()

        await self.token_repo.create(
            user_id=user.id,
            token_hash=refresh_hash,
            device_info=device_info,
            ip_address=ip,
            expires_at=datetime.now(timezone.utc) + timedelta(
                days=settings.REFRESH_TOKEN_EXPIRE_DAYS
            )
        )
        await self.user_repo.update_last_login(user.id)

        return {
            "access_token": access_token,
            "refresh_token": raw_refresh,
            "token_type": "bearer",
            "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        }

    async def get_user_by_uid(self, uid: str):
        """Get user by uid"""
        user = await self.user_repo.get_by_uid(uid)
        if not user:
            raise NotFoundException("User not found")
        return user

    async def refresh_access_token(self, raw_refresh_token: str):
        token_hash = hashlib.sha256(raw_refresh_token.encode()).hexdigest()
        token = await self.token_repo.get_valid_token(token_hash)
        if not token:
            raise UnauthorizedException("Invalid or expired refresh token")

        user = await self.user_repo.get_by_id(token.user_id)
        if not user:
            raise NotFoundException("User not found")

        new_access = self.create_access_token(user.id, user.role)
        return {"access_token": new_access, "token_type": "bearer"}

    async def logout(self, raw_refresh_token: str):
        token_hash = hashlib.sha256(raw_refresh_token.encode()).hexdigest()
        await self.token_repo.revoke(token_hash)