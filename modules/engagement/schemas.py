from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class RecentlyViewedBase(BaseModel):
    product_id: int


class RecentlyViewedCreate(RecentlyViewedBase):
    user_id: Optional[int] = None
    session_id: Optional[str] = None


class RecentlyViewedOut(RecentlyViewedBase):
    id: int
    uid: str
    user_id: Optional[int] = None
    session_id: Optional[str] = None
    viewed_at: datetime

    class Config:
        from_attributes = True


class CompareItemBase(BaseModel):
    product_id: int


class CompareItemCreate(CompareItemBase):
    pass


class CompareItemOut(CompareItemBase):
    id: int
    uid: str
    compare_list_id: int

    class Config:
        from_attributes = True


class CompareListBase(BaseModel):
    user_id: Optional[int] = None
    session_id: Optional[str] = None


class CompareListCreate(CompareListBase):
    pass


class CompareListOut(CompareListBase):
    id: int
    uid: str
    items: list[CompareItemOut] = []
    created_at: datetime

    class Config:
        from_attributes = True


class ProductQuestionBase(BaseModel):
    product_id: int
    question: str


class ProductQuestionCreate(ProductQuestionBase):
    pass


class ProductQuestionUpdate(BaseModel):
    uid: Optional[str] = None
    answer: Optional[str] = None
    is_approved: Optional[bool] = None


class ProductQuestionOut(ProductQuestionBase):
    id: int
    uid: str
    user_id: int
    answer: Optional[str] = None
    answered_by: Optional[int] = None
    is_approved: bool
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class ProductNotifyBase(BaseModel):
    product_id: int
    email: str
    user_id: Optional[int] = None


class ProductNotifyCreate(ProductNotifyBase):
    pass


class ProductNotifyOut(ProductNotifyBase):
    id: int
    uid: str
    is_notified: bool
    notified_at: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True
