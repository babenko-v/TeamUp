from typing import List, Set, Optional
import uuid

from fastapi import APIRouter, Depends, status, HTTPException
from dishka.integrations.fastapi import FromDishka, DishkaRoute

from application.notifications.dto import (
    NotificationDTO,
    CreateNotificationDTO,
    UpdateNotificationDTO,

    ResolveInviteDTO
)

from domain.user.model import User as DomainUser
from application.notifications.services import NotificationService

router = APIRouter(prefix="/notifications",
                   tags=["Notifications"],
                   route_class=DishkaRoute)

# =========================================================================
# CRUD OPERATIONS
# =========================================================================

@router.get("/all_notifications", response_model=List[NotificationDTO])
async def get_all_notifications(
    notification_service: FromDishka[NotificationService]
):
    return await notification_service.get_all_notifications()

@router.get("/{notification_id}", response_model=Optional[NotificationDTO])
async def get_notification_by_id(
    project_id: uuid.UUID,
    notification_service: FromDishka[NotificationService]
):
    return await notification_service.get_by_id(project_id)

@router.get("/", response_model=List[NotificationDTO])
async def get_notifications_by_user(
    notification_service: FromDishka[NotificationService],
    current_user: FromDishka[DomainUser],
):
    return await notification_service.get_notifications_by_user(current_user.id)

@router.post("/", response_model=NotificationDTO, status_code=status.HTTP_201_CREATED)
async def create_notification(
    notification_data: CreateNotificationDTO,
    current_user: FromDishka[DomainUser],
    notification_service: FromDishka[NotificationService],
):
    new_notification = await notification_service.create_notification(notification_data)

    return new_notification

@router.patch("/{notification_id}", response_model=Optional[NotificationDTO])
async def update_notification(
    notification_id: uuid.UUID,
    update_data: UpdateNotificationDTO,
    current_user: FromDishka[DomainUser],
    notification_service: FromDishka[NotificationService],
):
    return await notification_service.update_notification(current_user, update_data, notification_id)

@router.delete("/{notification_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_notification(
    notification_id: uuid.UUID,
    current_user: FromDishka[DomainUser],
    notification_service: FromDishka[NotificationService],
):
    await notification_service.delete_notification(notification_id, current_user)


# =========================================================================
# OTHERS OPERATIONS
# =========================================================================

@router.post("/mark_as_read", status_code=status.HTTP_200_OK)
async def mark_as_read(
    notification_ids: List[uuid.UUID],
    notification_service: FromDishka[NotificationService],
):
   await notification_service.mark_as_read(notification_ids)

@router.post("/resolve_invite/{notification_id}", status_code=status.HTTP_200_OK)
async def resolve_invites(
    notification_id: uuid.UUID,
    current_user: FromDishka[DomainUser],
    notification_service: FromDishka[NotificationService],
    dto: ResolveInviteDTO,
):
   await notification_service.resolve_invite(current_user=current_user,
                                             notification_id=notification_id,
                                             dto=dto)

