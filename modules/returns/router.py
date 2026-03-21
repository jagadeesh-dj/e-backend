from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from dependencies import get_db, get_current_user
from modules.returns import schemas, service as return_service
from core.responses import success_response

router = APIRouter(prefix="/returns", tags=["Returns"])


@router.post("", response_model=success_response)
async def create_return_request(
    data: schemas.ReturnRequestCreate,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    svc = return_service.ReturnService(db)
    result = await svc.create_return_request(current_user.id, data)
    return success_response(data=result, message="Return request created successfully")


@router.get("", response_model=success_response)
async def get_my_returns(
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    svc = return_service.ReturnService(db)
    result = await svc.get_user_returns(current_user.id)
    return success_response(data=result)


@router.get("/all", response_model=success_response)
async def get_all_returns(
    status: str = None,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    svc = return_service.ReturnService(db)
    result = await svc.get_all_returns(status)
    return success_response(data=result)


@router.get("/order/{order_id}", response_model=success_response)
async def get_order_returns(
    order_id: int,
    db: AsyncSession = Depends(get_db)
):
    svc = return_service.ReturnService(db)
    result = await svc.get_order_returns(order_id)
    return success_response(data=result)


@router.get("/{return_id}", response_model=success_response)
async def get_return_request(
    return_id: int,
    db: AsyncSession = Depends(get_db)
):
    svc = return_service.ReturnService(db)
    result = await svc.get_return_request(return_id)
    return success_response(data=result)


@router.get("/uid/{uid}", response_model=success_response)
async def get_return_request_by_uid(
    uid: str,
    db: AsyncSession = Depends(get_db)
):
    svc = return_service.ReturnService(db)
    result = await svc.get_return_request_by_uid(uid)
    return success_response(data=result)


@router.put("/{return_id}/status", response_model=success_response)
async def update_return_status(
    return_id: int,
    status: str,
    admin_notes: str = None,
    db: AsyncSession = Depends(get_db)
):
    svc = return_service.ReturnService(db)
    result = await svc.update_return_status(return_id, status, admin_notes)
    return success_response(data=result)


@router.put("/{return_id}/schedule-pickup", response_model=success_response)
async def schedule_pickup(
    return_id: int,
    pickup_date: str,
    pickup_time_slot: str,
    db: AsyncSession = Depends(get_db)
):
    svc = return_service.ReturnService(db)
    result = await svc.schedule_pickup(return_id, pickup_date, pickup_time_slot)
    return success_response(data=result)


@router.put("/{return_id}/initiate-refund", response_model=success_response)
async def initiate_refund(
    return_id: int,
    refund_method: str,
    refund_reference: str,
    db: AsyncSession = Depends(get_db)
):
    svc = return_service.ReturnService(db)
    result = await svc.initiate_refund(return_id, refund_method, refund_reference)
    return success_response(data=result)


@router.put("/{return_id}/complete", response_model=success_response)
async def complete_return(
    return_id: int,
    db: AsyncSession = Depends(get_db)
):
    svc = return_service.ReturnService(db)
    result = await svc.complete_return(return_id)
    return success_response(data=result)


@router.put("/{return_id}/cancel", response_model=success_response)
async def cancel_return(
    return_id: int,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    svc = return_service.ReturnService(db)
    result = await svc.cancel_return(return_id)
    return success_response(message="Return cancelled successfully")
