from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from db.session import get_db
from modules.reviews.service import ReviewService
from modules.reviews.schemas import ReviewCreate, ReviewOut
from dependencies import get_current_user
from utils.pagination import PaginationParams
from core.responses import ApiResponse, PaginatedResponse, PaginationMeta

router = APIRouter(prefix="/reviews", tags=["Reviews"])


@router.get("/product/{product_id}", response_model=PaginatedResponse[ReviewOut])
async def get_product_reviews(
    product_id: int,
    pagination: PaginationParams = Depends(),
    db: AsyncSession = Depends(get_db)
):
    reviews, total = await ReviewService(db).get_product_reviews(
        product_id, pagination.page, pagination.page_size
    )
    total_pages = (total + pagination.page_size - 1) // pagination.page_size if pagination.page_size > 0 else 0
    return PaginatedResponse(
        success=True,
        message="Reviews retrieved successfully",
        data=[ReviewOut.model_validate(r) for r in reviews],
        pagination=PaginationMeta(
            page=pagination.page,
            page_size=pagination.page_size,
            total=total,
            total_pages=total_pages,
            has_next=pagination.page < total_pages,
            has_prev=pagination.page > 1
        )
    )


@router.post("/product/{product_id}", status_code=201, response_model=ApiResponse[ReviewOut])
async def create_review(
    product_id: int,
    review: ReviewCreate,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    created_review = await ReviewService(db).create_review(
        user_id=current_user.id,
        product_id=product_id,
        rating=review.rating,
        title=review.title,
        body=review.body
    )
    return ApiResponse(
        success=True,
        message="Review created successfully",
        data=ReviewOut.model_validate(created_review)
    )


@router.put("/{review_id}", response_model=ApiResponse[ReviewOut])
async def update_review(
    review_id: int,
    review: ReviewCreate,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    updated_review = await ReviewService(db).update_review(
        user_id=current_user.id,
        review_id=review_id,
        rating=review.rating,
        title=review.title,
        body=review.body
    )
    return ApiResponse(
        success=True,
        message="Review updated successfully",
        data=ReviewOut.model_validate(updated_review)
    )


@router.put("/uid/{uid}", response_model=ApiResponse[ReviewOut])
async def update_review_by_uid(
    uid: str,
    review: ReviewCreate,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    updated_review = await ReviewService(db).update_review_by_uid(
        user_id=current_user.id,
        uid=uid,
        rating=review.rating,
        title=review.title,
        body=review.body
    )
    return ApiResponse(
        success=True,
        message="Review updated successfully",
        data=ReviewOut.model_validate(updated_review)
    )


@router.delete("/{review_id}", status_code=200, response_model=ApiResponse)
async def delete_review(
    review_id: int,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    await ReviewService(db).delete_review(current_user.id, review_id)
    return ApiResponse(
        success=True,
        message="Review deleted successfully",
        data=None
    )


@router.delete("/uid/{uid}", status_code=200, response_model=ApiResponse)
async def delete_review_by_uid(
    uid: str,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    await ReviewService(db).delete_review_by_uid(current_user.id, uid)
    return ApiResponse(
        success=True,
        message="Review deleted successfully",
        data=None
    )