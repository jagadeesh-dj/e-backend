from sqlalchemy.ext.asyncio import AsyncSession
from modules.reviews.repository import ReviewRepository
from modules.products.repository import ProductRepository
from modules.orders.repository import OrderRepository
from core.exceptions import NotFoundException, BadRequestException, ForbiddenException


class ReviewService:
    def __init__(self, db: AsyncSession):
        self.review_repo = ReviewRepository(db)
        self.product_repo = ProductRepository(db)
        self.order_repo = OrderRepository(db)

    async def create_review(self, user_id: int, product_id: int, rating: int, title: str = None, body: str = None):
        # Check if product exists
        product = await self.product_repo.get_by_id(product_id)
        if not product:
            raise NotFoundException("Product not found")

        # Check if user has purchased the product (verified purchase)
        # For now, we'll skip this check
        # orders = await self.order_repo.get_delivered_order_with_product(user_id, product_id)

        # Check if user already reviewed the product
        existing = await self.review_repo.get_by_user_product(user_id, product_id)
        if existing:
            raise BadRequestException("You have already reviewed this product")

        # Create review
        review_data = {
            "user_id": user_id,
            "product_id": product_id,
            "rating": rating,
            "title": title,
            "body": body,
            "is_verified": False,  # Would check if user has purchased
            "is_approved": True,   # Auto-approve for now
        }

        review = await self.review_repo.create(review_data)

        # Update product rating
        await self._update_product_rating(product_id)

        return review

    async def get_by_uid(self, uid: str):
        """Get review by uid"""
        review = await self.review_repo.get_by_uid(uid)
        if not review:
            raise NotFoundException("Review not found")
        return review

    async def get_product_reviews(self, product_id: int, page: int = 1, page_size: int = 20):
        # Check if product exists
        product = await self.product_repo.get_by_id(product_id)
        if not product:
            raise NotFoundException("Product not found")
        
        return await self.review_repo.get_by_product(product_id, page, page_size)

    async def update_review(self, user_id: int, review_id: int, rating: int = None, title: str = None, body: str = None):
        review = await self.review_repo.get_by_id(review_id)
        if not review:
            raise NotFoundException("Review not found")

        if review.user_id != user_id:
            raise ForbiddenException("You can only update your own reviews")

        update_data = {}
        if rating:
            update_data["rating"] = rating
        if title is not None:
            update_data["title"] = title
        if body is not None:
            update_data["body"] = body

        updated_review = await self.review_repo.update(review_id, update_data)

        # Update product rating
        await self._update_product_rating(review.product_id)

        return updated_review

    async def update_review_by_uid(self, user_id: int, uid: str, rating: int = None, title: str = None, body: str = None):
        """Update review by uid"""
        review = await self.review_repo.get_by_uid(uid)
        if not review:
            raise NotFoundException("Review not found")

        if review.user_id != user_id:
            raise ForbiddenException("You can only update your own reviews")

        update_data = {}
        if rating:
            update_data["rating"] = rating
        if title is not None:
            update_data["title"] = title
        if body is not None:
            update_data["body"] = body

        updated_review = await self.review_repo.update(review.id, update_data)

        # Update product rating
        await self._update_product_rating(review.product_id)

        return updated_review

    async def delete_review(self, user_id: int, review_id: int):
        review = await self.review_repo.get_by_id(review_id)
        if not review:
            raise NotFoundException("Review not found")

        if review.user_id != user_id:
            raise ForbiddenException("You can only delete your own reviews")

        product_id = review.product_id
        await self.review_repo.delete(review_id)

        # Update product rating
        await self._update_product_rating(product_id)

        return {"message": "Review deleted successfully"}

    async def delete_review_by_uid(self, user_id: int, uid: str):
        """Delete review by uid"""
        review = await self.review_repo.get_by_uid(uid)
        if not review:
            raise NotFoundException("Review not found")

        if review.user_id != user_id:
            raise ForbiddenException("You can only delete your own reviews")

        product_id = review.product_id
        await self.review_repo.delete(review.id)

        # Update product rating
        await self._update_product_rating(product_id)

        return {"message": "Review deleted successfully"}

    async def _update_product_rating(self, product_id: int):
        avg_rating, count = await self.review_repo.get_rating_stats(product_id)
        # Would update product rating in product repo