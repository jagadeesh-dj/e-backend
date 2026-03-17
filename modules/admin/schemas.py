from pydantic import BaseModel, EmailStr, field_validator
from datetime import datetime
from typing import Optional
import re
from modules.users.models import UserRole


class DashboardStats(BaseModel):
    total_users: int
    total_orders: int
    total_revenue: float
    pending_orders: int
    low_stock_products: int


class OrderStatusUpdate(BaseModel):
    status: str


class UserStatusUpdate(BaseModel):
    is_active: bool


class UserCreateAdmin(BaseModel):
    email: EmailStr
    phone: str | None = None
    password: str
    first_name: str
    last_name: str
    role: UserRole = UserRole.BUYERS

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