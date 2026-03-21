from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from dependencies import get_db, get_current_user
from modules.notifications import schemas, service as notification_service
from core.responses import success_response

router = APIRouter(prefix="/notifications", tags=["Notifications"])


@router.get("", response_model=success_response)
async def get_notifications(
    unread_only: bool = False,
    limit: int = 50,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    svc = notification_service.NotificationService(db)
    result = await svc.get_user_notifications(current_user.id, unread_only, limit)
    return success_response(data=result)


@router.get("/unread-count", response_model=success_response)
async def get_unread_count(
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    svc = notification_service.NotificationService(db)
    count = await svc.get_unread_count(current_user.id)
    return success_response(data={"count": count})


@router.put("/{notification_id}/read", response_model=success_response)
async def mark_as_read(
    notification_id: int,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    svc = notification_service.NotificationService(db)
    result = await svc.mark_as_read(notification_id, current_user.id)
    return success_response(data=result)


@router.put("/uid/{uid}/read", response_model=success_response)
async def mark_as_read_by_uid(
    uid: str,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    svc = notification_service.NotificationService(db)
    result = await svc.mark_as_read_by_uid(uid, current_user.id)
    return success_response(data=result)


@router.put("/read-all", response_model=success_response)
async def mark_all_as_read(
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    svc = notification_service.NotificationService(db)
    await svc.mark_all_as_read(current_user.id)
    return success_response(message="All notifications marked as read")


@router.delete("/{notification_id}", response_model=success_response)
async def delete_notification(
    notification_id: int,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    svc = notification_service.NotificationService(db)
    await svc.delete_notification(notification_id, current_user.id)
    return success_response(message="Notification deleted")


@router.get("/uid/{uid}", response_model=success_response)
async def get_notification_by_uid(
    uid: str,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    svc = notification_service.NotificationService(db)
    result = await svc.get_by_uid(uid, current_user.id)
    return success_response(data=result)


@router.delete("/uid/{uid}", response_model=success_response)
async def delete_notification_by_uid(
    uid: str,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    svc = notification_service.NotificationService(db)
    await svc.delete_notification_by_uid(uid, current_user.id)
    return success_response(message="Notification deleted")


@router.get("/preferences", response_model=success_response)
async def get_preferences(
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    svc = notification_service.NotificationService(db)
    result = await svc.get_preferences(current_user.id)
    return success_response(data=result)


@router.put("/preferences", response_model=success_response)
async def update_preferences(
    data: schemas.NotificationPreferenceUpdate,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    svc = notification_service.NotificationService(db)
    result = await svc.update_preferences(current_user.id, data.model_dump(exclude_unset=True))
    return success_response(data=result)


@router.post("/subscribe", response_model=success_response)
async def subscribe(
    data: schemas.SubscriberCreate,
    db: AsyncSession = Depends(get_db)
):
    svc = notification_service.NotificationService(db)
    result = await svc.subscribe(data.email, data.name)
    return success_response(data=result, message="Subscribed successfully")


@router.post("/unsubscribe", response_model=success_response)
async def unsubscribe(
    email: str,
    db: AsyncSession = Depends(get_db)
):
    svc = notification_service.NotificationService(db)
    await svc.unsubscribe(email)
    return success_response(message="Unsubscribed successfully")
