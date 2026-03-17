from sqlalchemy.ext.asyncio import AsyncSession
from modules.categories.repository import CategoryRepository
from modules.categories.schemas import CategoryCreate, CategoryUpdate
from core.exceptions import NotFoundException, BadRequestException


class CategoryService:
    def __init__(self, db: AsyncSession):
        self.repo = CategoryRepository(db)

    async def get_all_categories(self):
        return await self.repo.get_all()
    
    
    async def get_parent_categories(self, search=None):
        return await self.repo.get_parent(search)
    
    async def get_child_categories(self, search=None):
        return await self.repo.get_child(search)

    async def get_category_tree(self, search: str | None = None):
        # Get root categories
        root_categories = await self.repo.get_tree(parent_id=None)

        # Build tree recursively
        async def build_tree(parent_id):
            children = await self.repo.get_tree(parent_id=parent_id)
            result = []
            for child in children:
                result.append({
                    "id": child.id,
                    "name": child.name,
                    "slug": child.slug,
                    "description": child.description,
                    "image_url": child.image_url,
                    "is_active": child.is_active,
                    "sort_order": child.sort_order,
                    "parent_id": child.parent_id,
                    "created_at": child.created_at,
                    "children": await build_tree(child.id)
                })
            return result

        tree = []
        for category in root_categories:
            tree.append({
                "id": category.id,
                "name": category.name,
                "slug": category.slug,
                "description": category.description,
                "image_url": category.image_url,
                "is_active": category.is_active,
                "sort_order": category.sort_order,
                "parent_id": category.parent_id,
                "created_at": category.created_at,
                "children": await build_tree(category.id)
            })

        if not search:
            return tree

        search_text = search.lower().strip()
        if not search_text:
            return tree

        def filter_tree(nodes: list[dict]) -> list[dict]:
            filtered_nodes: list[dict] = []
            for node in nodes:
                children = filter_tree(node.get("children", []))
                if search_text in node["name"].lower() or children:
                    filtered_nodes.append({**node, "children": children})
            return filtered_nodes

        return filter_tree(tree)

    async def get_category_by_slug(self, slug: str):
        category = await self.repo.get_by_slug(slug)
        if not category:
            raise NotFoundException("Category not found")
        return category

    async def create_category(self, payload: CategoryCreate):
        # Check if slug is unique
        if await self.repo.get_by_slug(payload.slug):
            raise BadRequestException("Category with this slug already exists")
        
        category_data = payload.model_dump()
        category = await self.repo.create(category_data)
        return category

    async def update_category(self, category_id: int, payload: CategoryUpdate):
        category = await self.repo.get_by_id(category_id)
        if not category:
            raise NotFoundException("Category not found")
        
        # Check slug uniqueness if changing
        if payload.slug and payload.slug != category.slug:
            if await self.repo.get_by_slug(payload.slug):
                raise BadRequestException("Category with this slug already exists")
        
        update_data = payload.model_dump(exclude_unset=True)
        return await self.repo.update(category_id, update_data)

    async def delete_category(self, category_id: int):
        category = await self.repo.get_by_id(category_id)
        if not category:
            raise NotFoundException("Category not found")
        
        # Check if category has children
        children = await self.repo.get_tree(parent_id=category_id)
        if children:
            raise BadRequestException("Cannot delete category with subcategories")
        
        await self.repo.delete(category_id)
        return {"message": "Category deleted successfully"}

