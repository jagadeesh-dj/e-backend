from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from dependencies import get_db, get_current_user
from modules.engagement import schemas, service as engagement_service
from core.responses import success_response

router = APIRouter(prefix="/engagement", tags=["Engagement"])


@router.post("/recently-viewed", response_model=success_response)
async def add_recently_viewed(
    product_id: int,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    svc = engagement_service.EngagementService(db)
    result = await svc.add_recently_viewed(user_id=current_user.id, product_id=product_id)
    return success_response(data=result)


@router.get("/recently-viewed", response_model=success_response)
async def get_recently_viewed(
    limit: int = 20,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    svc = engagement_service.EngagementService(db)
    result = await svc.get_recently_viewed(user_id=current_user.id, limit=limit)
    return success_response(data=result)


@router.delete("/recently-viewed", response_model=success_response)
async def clear_recently_viewed(
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    svc = engagement_service.EngagementService(db)
    await svc.clear_recently_viewed(user_id=current_user.id)
    return success_response(message="Recently viewed cleared")


@router.post("/compare", response_model=success_response)
async def add_to_compare(
    product_id: int,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    svc = engagement_service.EngagementService(db)
    result = await svc.add_to_compare(user_id=current_user.id, product_id=product_id)
    return success_response(data=result)


@router.delete("/compare/{product_id}", response_model=success_response)
async def remove_from_compare(
    product_id: int,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    svc = engagement_service.EngagementService(db)
    await svc.remove_from_compare(user_id=current_user.id, product_id=product_id)
    return success_response(message="Product removed from compare list")


@router.get("/compare", response_model=success_response)
async def get_compare_list(
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    svc = engagement_service.EngagementService(db)
    result = await svc.get_compare_list(user_id=current_user.id)
    return success_response(data=result)


@router.post("/questions", response_model=success_response)
async def ask_question(
    product_id: int,
    question: str,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    svc = engagement_service.EngagementService(db)
    result = await svc.ask_question(current_user.id, product_id, question)
    return success_response(data=result)


@router.get("/questions/{product_id}", response_model=success_response)
async def get_product_questions(
    product_id: int,
    approved_only: bool = True,
    db: AsyncSession = Depends(get_db)
):
    svc = engagement_service.EngagementService(db)
    result = await svc.get_product_questions(product_id, approved_only)
    return success_response(data=result)


@router.get("/questions/uid/{uid}", response_model=success_response)
async def get_question_by_uid(
    uid: str,
    db: AsyncSession = Depends(get_db)
):
    svc = engagement_service.EngagementService(db)
    result = await svc.get_question_by_uid(uid)
    return success_response(data=result)


@router.put("/questions/{question_id}/answer", response_model=success_response)
async def answer_question(
    question_id: int,
    answer: str,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    svc = engagement_service.EngagementService(db)
    result = await svc.answer_question(question_id, answer, current_user.id)
    return success_response(data=result)


@router.post("/notify", response_model=success_response)
async def notify_when_available(
    product_id: int,
    email: str,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    svc = engagement_service.EngagementService(db)
    result = await svc.notify_when_available(product_id, email, current_user.id)
    return success_response(data=result)
