from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from modules.users.models import User, Address
from datetime import datetime
import uuid
import base64
from pathlib import Path

UPLOAD_DIR = Path("uploads/avatars")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

class UserRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, user_id: int) -> User | None:
        result = await self.db.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()

    async def get_by_uid(self, uid: str) -> User | None:
        result = await self.db.execute(select(User).where(User.uid == uid))
        return result.scalar_one_or_none()

    async def get_by_email(self, email: str) -> User | None:
        result = await self.db.execute(select(User).where(User.email == email))
        return result.scalar_one_or_none()

    async def create(self, user_data: dict) -> User:
        user = User(**user_data)
        self.db.add(user)
        await self.db.flush()
        await self.db.refresh(user)
        return user
    
    async def update(self, user_id: int, user_data: dict) -> User:

        user = await self.get_by_id(user_id=user_id)
        if not user:
            return None

        # 🔥 Handle avatar base64
        avatar_base64 = user_data.get("avatar_url")
        if avatar_base64:
            try:
                # Remove data:image/...;base64, prefix if exists
                if "," in avatar_base64:
                    avatar_base64 = avatar_base64.split(",")[1]

                image_bytes = base64.b64decode(avatar_base64)

                # Generate unique filename
                filename = f"{uuid.uuid4()}.png"
                file_path = UPLOAD_DIR / filename

                # Save file
                with open(file_path, "wb") as f:
                    f.write(image_bytes)

                # Replace base64 with file path
                user_data["avatar_url"] = str(file_path)

            except Exception:
                raise ValueError("Invalid base64 image")

        # 🔥 Update other fields
        for key, value in user_data.items():
            setattr(user, key, value)

        await self.db.flush()
        await self.db.refresh(user)

        return user

    async def update_last_login(self, user_id: int) -> None:
        await self.db.execute(
            update(User)
            .where(User.id == user_id)
            .values(last_login_at=datetime.utcnow())
        )
        await self.db.flush()


class AddressRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, address_id: int) -> Address | None:
        result = await self.db.execute(select(Address).where(Address.id == address_id))
        return result.scalar_one_or_none()

    async def get_by_uid(self, address_uid: str) -> Address | None:
        result = await self.db.execute(select(Address).where(Address.uid == address_uid.strip()))
        return result.scalar_one_or_none()

    async def get_by_user(self, user_id: int) -> list[Address]:
        result = await self.db.execute(
            select(Address)
            .where(Address.user_id == user_id, Address.is_active == True)
            .order_by(Address.is_default.desc(), Address.created_at.desc())
        )
        return list(result.scalars().all())

    async def get_default(self, user_id: int, address_type: str = "shipping") -> Address | None:
        result = await self.db.execute(
            select(Address).where(
                Address.user_id == user_id,
                Address.address_type == address_type,
                Address.is_default == True,
                Address.is_active == True
            )
        )
        return result.scalar_one_or_none()

    async def create(self, user_id:int, address_data: dict) -> Address:
        # if address_data.get("is_default"):
        #     await self.clear_defaults(user_id, address_data.get("address_type", "shipping"))
        
        address = Address(
                user_id = user_id, 
                **address_data)
        self.db.add(address)
        await self.db.flush()
        await self.db.refresh(address)

        return address

    async def update(self, address_id: int, address_data: dict) -> Address | None:
        address = await self.get_by_id(address_id)
        if address:
            if address_data.get("is_default"):
                await self.clear_defaults(address.user_id, address.address_type)
            for key, value in address_data.items():
                setattr(address, key, value)
            await self.db.flush()
        return address

    async def delete(self, address_uid: str) -> bool:
        address = await self.get_by_uid(address_uid)
        if address:
            address.is_active = False
            await self.db.flush()
            await self.db.refresh(address)
            return True
        return False

    async def clear_defaults(self, user_id: int, address_type: str) -> None:
        await self.db.execute(
            update(Address)
            .where(Address.user_id == user_id, Address.address_type == address_type)
            .values(is_default=False)
        )
        await self.db.flush()