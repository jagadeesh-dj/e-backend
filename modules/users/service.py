from sqlalchemy.ext.asyncio import AsyncSession
from modules.users.repository import UserRepository, AddressRepository
from modules.users.schemas import UserCreate, AddressCreate, AddressUpdate, UserUpdate, AddressOut
from core.exceptions import NotFoundException, BadRequestException
from core.security import security_manager
import uuid


class UserService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.user_repo = UserRepository(db)
        self.address_repo = AddressRepository(db)

    async def create_user(self, payload: UserCreate) -> dict:
        existing_user = await self.user_repo.get_by_email(payload.email)
        if existing_user:
            raise BadRequestException("User with this email already exists")

        hashed_password = security_manager.hash_password(payload.password)

        user_data = {
            "email": payload.email,
            "phone": payload.phone,
            "hashed_password": hashed_password,
            "first_name": payload.first_name,
            "last_name": payload.last_name,
            "role": "buyers",
        }

        user = await self.user_repo.create(user_data)
        return user

    async def get_by_uid(self, uid: str) -> dict:
        """Get user by uid"""
        user = await self.user_repo.get_by_uid(uid)
        if not user:
            raise NotFoundException("User not found")
        return user

    async def update_user(self, user_id: int, payload: UserUpdate) -> dict:
        user = await self.user_repo.get_by_id(user_id)
        if not user:
            raise NotFoundException("User Not Found")
        result = await self.user_repo.update(user_id=user_id, user_data=payload.model_dump(exclude_unset=True))
        await self.db.commit()
        return result

    async def update_user_by_uid(self, uid: str, payload: UserUpdate) -> dict:
        """Update user by uid"""
        user = await self.user_repo.get_by_uid(uid)
        if not user:
            raise NotFoundException("User Not Found")
        result = await self.user_repo.update(user_id=user.id, user_data=payload.model_dump(exclude_unset=True))
        await self.db.commit()
        return result

    async def create_address(self, user_id: int, data: AddressCreate) -> AddressCreate:
        address = await self.address_repo.create(user_id,data.model_dump())
        return address

    async def get_addresses(self, user_id: int) -> list[AddressOut]:
        addresses = await self.address_repo.get_by_user(user_id)
        return addresses

    async def get_address(self, user_id: int, address_uid: str) -> AddressCreate:
        address = await self.address_repo.get_by_id(address_uid)
        if not address or address.user_id != user_id:
            raise NotFoundException("Address not found")
        return address

    async def update_address(self, user_id: int, address_id: int, data: AddressUpdate) -> AddressCreate:
        address = await self.address_repo.get_by_id(address_id)
        if not address or address.user_id != user_id:
            raise NotFoundException("Address not found")
        
        result = await self.address_repo.update(address_id, data.model_dump(exclude_unset=True))
        await self.db.commit()
        return result

    async def delete_address(self, user_id: int, address_uid: str) -> bool:
        address = await self.address_repo.get_by_id(address_uid)
        if not address or address.user_id != user_id:
            raise NotFoundException("Address not found")
        
        result = await self.address_repo.delete(address_uid)
        return result