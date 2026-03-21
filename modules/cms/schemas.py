from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class PageBase(BaseModel):
    title: str
    slug: str
    content: str
    page_type: str = "custom"
    meta_title: Optional[str] = None
    meta_desc: Optional[str] = None
    is_published: Optional[bool] = False
    is_active: Optional[bool] = True
    sort_order: Optional[int] = 0


class PageCreate(PageBase):
    pass


class PageUpdate(BaseModel):
    uid: Optional[str] = None
    title: Optional[str] = None
    slug: Optional[str] = None
    content: Optional[str] = None
    page_type: Optional[str] = None
    meta_title: Optional[str] = None
    meta_desc: Optional[str] = None
    is_published: Optional[bool] = None
    is_active: Optional[bool] = None
    sort_order: Optional[int] = None


class PageOut(PageBase):
    id: int
    uid: str
    created_at: datetime

    class Config:
        from_attributes = True


class BannerBase(BaseModel):
    title: str
    subtitle: Optional[str] = None
    image_url: str
    link_url: Optional[str] = None
    link_text: Optional[str] = None
    position: str
    position_order: Optional[int] = 0
    is_active: Optional[bool] = True
    starts_at: Optional[str] = None
    ends_at: Optional[str] = None


class BannerCreate(BannerBase):
    pass


class BannerUpdate(BaseModel):
    uid: Optional[str] = None
    title: Optional[str] = None
    subtitle: Optional[str] = None
    image_url: Optional[str] = None
    link_url: Optional[str] = None
    link_text: Optional[str] = None
    position: Optional[str] = None
    position_order: Optional[int] = None
    is_active: Optional[bool] = None
    starts_at: Optional[str] = None
    ends_at: Optional[str] = None


class BannerOut(BannerBase):
    id: int
    uid: str
    created_at: datetime

    class Config:
        from_attributes = True


class MenuItemBase(BaseModel):
    title: str
    url: str
    icon: Optional[str] = None
    sort_order: Optional[int] = 0
    is_active: Optional[bool] = True
    parent_id: Optional[int] = None


class MenuItemCreate(MenuItemBase):
    pass


class MenuItemOut(MenuItemBase):
    id: int
    uid: str
    menu_id: int
    created_at: datetime

    class Config:
        from_attributes = True


class MenuBase(BaseModel):
    name: str
    location: str
    is_active: Optional[bool] = True


class MenuCreate(MenuBase):
    pass


class MenuUpdate(BaseModel):
    uid: Optional[str] = None
    name: Optional[str] = None
    location: Optional[str] = None
    is_active: Optional[bool] = None


class MenuOut(MenuBase):
    id: int
    uid: str
    items: list[MenuItemOut] = []
    created_at: datetime

    class Config:
        from_attributes = True


class FAQCategoryBase(BaseModel):
    name: str
    slug: str
    sort_order: Optional[int] = 0
    is_active: Optional[bool] = True


class FAQCategoryCreate(FAQCategoryBase):
    pass


class FAQCategoryUpdate(BaseModel):
    uid: Optional[str] = None
    name: Optional[str] = None
    slug: Optional[str] = None
    sort_order: Optional[int] = None
    is_active: Optional[bool] = None


class FAQCategoryOut(FAQCategoryBase):
    id: int
    uid: str

    class Config:
        from_attributes = True


class FAQBase(BaseModel):
    category_id: int
    question: str
    answer: str
    sort_order: Optional[int] = 0
    is_active: Optional[bool] = True


class FAQCreate(FAQBase):
    pass


class FAQUpdate(BaseModel):
    uid: Optional[str] = None
    category_id: Optional[int] = None
    question: Optional[str] = None
    answer: Optional[str] = None
    sort_order: Optional[int] = None
    is_active: Optional[bool] = None


class FAQOut(FAQBase):
    id: int
    uid: str
    created_at: datetime

    class Config:
        from_attributes = True
