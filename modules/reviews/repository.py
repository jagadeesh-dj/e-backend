from sqlalchemy import select, and_, func
from sqlalchemy.ext.asyncio import AsyncSession
from modules.reviews.models import Review
from modules.reviews.models import Review, ReviewImage


class ReviewRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, review_id: int) -> Review | None:
        result = await self.db.execute(
            select(Review).where(Review.id == review_id)
        )
        return result.scalar_one_or_none()

    async def get_by_uid(self, uid: str) -> Review | None:
        result = await self.db.execute(
            select(Review).where(Review.uid == uid)
        )
        return result.scalar_one_or_none()

    async def get_by_user_product(self, user_id: int, product_id: int) -> Review | None:
        result = await self.db.execute(
            select(Review).where(
                and_(
                    Review.user_id == user_id,
                    Review.product_id == product_id
                )
            )
        )
        return result.scalar_one_or_none()

    async def get_by_product(self, product_id: int, page: int = 1, page_size: int = 20):
        offset = (page - 1) * page_size
        
        # Get total count
        count_result = await self.db.execute(
            select(func.count()).select_from(Review).where(Review.product_id == product_id)
        )
        total = count_result.scalar()
        
        # Get reviews
        query = (
            select(Review)
            .where(Review.product_id == product_id)
            .order_by(Review.created_at.desc())
            .offset(offset)
            .limit(page_size)
        )
        result = await self.db.execute(query)
        reviews = result.scalars().all()
        
        return list(reviews), total

    async def create(self, review_data: dict) -> Review:
        review = Review(**review_data)
        self.db.add(review)
        await self.db.flush()
        return review

    async def update(self, review_id: int, review_data: dict) -> Review | None:
        review = await self.get_by_id(review_id)
        if review:
            for key, value in review_data.items():
                setattr(review, key, value)
            await self.db.flush()
        return review

    async def delete(self, review_id: int) -> bool:
        review = await self.get_by_id(review_id)
        if review:
            await self.db.delete(review)
            await self.db.flush()
            return True
        return False

    async def get_rating_stats(self, product_id: int) -> tuple[float, int]:
        result = await self.db.execute(
            select(
                func.avg(Review.rating),
                func.count(Review.id)
            ).where(Review.product_id == product_id)
        )
        row = result.one()
        avg_rating = float(row[0]) if row[0] else 0.0
        count = row[1] if row[1] else 0
        return avg_rating, count

    async def get_image_by_uid(self, uid: str) -> ReviewImage | None:
        result = await self.db.execute(
            select(ReviewImage).where(ReviewImage.uid == uid)
        )
        return result.scalar_one_or_none()