from pydantic import BaseModel, EmailStr, field_validator, ConfigDict
from pydantic import field_serializer

from datetime import datetime, date
from typing import Optional
import re
import base64
from pathlib import Path

class UserCreate(BaseModel):
    email: EmailStr
    phone: str | None = None
    password: str
    first_name: str
    last_name: str

    @field_validator("password")
    @classmethod
    def strong_password(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters")
        if not re.search(r"[A-Z]", v):
            raise ValueError("Password must contain an uppercase letter")
        if not re.search(r"[0-9]", v):
            raise ValueError("Password must contain a digit")
        return v


class UserOut(BaseModel):
    model_config = {"from_attributes": True}

    uid: str
    email: str
    first_name: str
    last_name: str
    role: str
    email: str
    dob: Optional[date] = None
    bio: Optional[str] = None
    avatar_url: Optional[str] = None
    gender: Optional[str] = None
    phone: Optional[str] = None
    is_verified: bool
    created_at: datetime

    @field_serializer("avatar_url")
    def encode_avatar(self, value):
        if value and Path(value).exists():
            with open(value, "rb") as f:
                encoded = base64.b64encode(f.read()).decode()
            return f"data:image/png;base64,{encoded}"
        return value

class UserUpdate(BaseModel):
    uid: Optional[str] = None
    first_name: str | None = None
    last_name: str | None = None
    phone: str | None = None
    avatar_url: str | None = None
    gender: Optional[str] = None
    bio: Optional[str] = None
    dob: Optional[date] = None


class AddressBase(BaseModel):
    address_type: str = "shipping"
    phone: str
    alternate_phone: Optional[str] = None
    address_line1: str
    address_line2: Optional[str] = None
    landmark: Optional[str] = None
    city: str
    state: str
    postal_code: str
    country: str = "India"
    is_default: bool = False


class AddressCreate(AddressBase):
    pass


class AddressUpdate(BaseModel):
    uid: Optional[str] = None
    address_type: Optional[str] = None
    phone: Optional[str] = None
    alternate_phone: Optional[str] = None
    address_line1: Optional[str] = None
    address_line2: Optional[str] = None
    landmark: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    postal_code: Optional[str] = None
    country: Optional[str] = None
    is_default: Optional[bool] = None
    is_active: Optional[bool] = None


class AddressOut(AddressBase):
    id: int
    uid: str
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)