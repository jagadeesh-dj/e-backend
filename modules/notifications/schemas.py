from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class NotificationBase(BaseModel):
    user_id: int
    type: str
    title: str
    message: str
    data: Optional[dict] = None


class NotificationCreate(NotificationBase):
    pass


class NotificationUpdate(BaseModel):
    uid: Optional[str] = None
    is_read: Optional[bool] = None


class NotificationOut(NotificationBase):
    id: int
    uid: str
    is_read: bool
    read_at: Optional[str] = None
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class NotificationPreferenceBase(BaseModel):
    user_id: int
    email_order: bool = True
    email_promotional: bool = True
    email_back_in_stock: bool = True
    push_order: bool = True
    push_promotional: bool = False
    sms_order: bool = True
    sms_promotional: bool = False


class NotificationPreferenceCreate(NotificationPreferenceBase):
    pass


class NotificationPreferenceUpdate(BaseModel):
    uid: Optional[str] = None
    email_order: Optional[bool] = None
    email_promotional: Optional[bool] = None
    email_back_in_stock: Optional[bool] = None
    push_order: Optional[bool] = None
    push_promotional: Optional[bool] = None
    sms_order: Optional[bool] = None
    sms_promotional: Optional[bool] = None


class NotificationPreferenceOut(NotificationPreferenceBase):
    id: int
    uid: str

    class Config:
        from_attributes = True


class SubscriberBase(BaseModel):
    email: str
    name: Optional[str] = None


class SubscriberCreate(SubscriberBase):
    pass


class SubscriberOut(SubscriberBase):
    id: int
    uid: str
    is_active: bool
    subscribed_at: datetime

    class Config:
        from_attributes = True
