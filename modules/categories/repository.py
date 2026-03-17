from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from modules.categories.models import Category
import uuid
import base64
from pathlib import Path


UPLOAD_DIR = Path("uploads/categories")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

class CategoryRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, category_id: int) -> Category | None:
        result = await self.db.execute(
            select(Category).where(Category.id == category_id)
        )
        return result.scalar_one_or_none()

    async def get_by_slug(self, slug: str) -> Category | None:
        result = await self.db.execute(
            select(Category).where(Category.slug == slug)
        )
        return result.scalar_one_or_none()

    async def get_all(self) -> list[Category]:
        result = await self.db.execute(
            select(Category)
            .where(Category.is_active == True)
            .order_by(Category.sort_order, Category.name)
        )
        return list(result.scalars().all())
    
    async def get_parent(self, search=None) -> list[Category]:

        query = select(Category).where(
            Category.is_active == True,
            Category.parent_id.is_(None)
        )

        if search:
            query = query.where(Category.name.ilike(f"%{search}%"))

        query = query.order_by(Category.sort_order, Category.name)

        result = await self.db.execute(query)

        return list(result.scalars().all())
    
    async def get_child(self, search=None) -> list[Category]:

        query = select(Category).where(
            Category.is_active == True,
            Category.parent_id.is_not(None)
        )

        if search:
            query = query.where(Category.name.ilike(f"%{search}%"))

        query = query.order_by(Category.sort_order, Category.name)

        result = await self.db.execute(query)

        return list(result.scalars().all())
        


    async def get_tree(self, parent_id: int = None) -> list[Category]:
        query = select(Category)
        if parent_id:
            query = query.where(Category.parent_id == parent_id)
        else:
            query = query.where(Category.parent_id == None)
        
        query = query.order_by(Category.sort_order, Category.name)
        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def create(self, category_data: dict) -> Category:

        # 🔥 Handle image base64
        avatar_base64 = category_data.get("image_url")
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
                category_data["image_url"] = str(file_path)

            except Exception:
                raise ValueError("Invalid base64 image")
            
        category = Category(**category_data)
        self.db.add(category)
        await self.db.flush()
        await self.db.refresh(category)
        return category

    async def update(self, category_id: int, category_data: dict) -> Category | None:

                # 🔥 Handle image base64
        avatar_base64 = category_data.get("image_url")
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
                category_data["image_url"] = str(file_path)

            except Exception:
                raise ValueError("Invalid base64 image")
            
        category = await self.get_by_id(category_id)
        if category:
            for key, value in category_data.items():
                setattr(category, key, value)
            await self.db.flush()
        return category

    async def delete(self, category_id: int) -> bool:
        category = await self.get_by_id(category_id)
        if category:
            await self.db.delete(category)
            await self.db.flush()
            return True
        return False