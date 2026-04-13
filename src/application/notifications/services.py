import uuid
import datetime
from typing import List, Optional

from domain.notification.model import (
    Notification,
    TextNotification,
    TeamInviteNotification,
    ProjectInviteNotification,
)

from domain.user.model import User as DomainUser

from application.uow.interfaces import IUnitOfWork
from application.notifications.interfaces import INotificationStrategyRegistry
from application.notifications.dto import (

    # Base Model DTO
    NotificationDTO,
    TextNotificationDTO,
    TeamInviteNotificationDTO,
    ProjectInviteNotificationDTO,

    # Creation model DTO
    CreateNotificationDTO,
    CreateTextNotificationDTO,
    CreateTeamInviteDTO,
    CreateProjectInviteDTO,

    # Updating model DTO
    UpdateNotificationDTO,
    UpdateTextNotificationDTO,
    UpdateTeamInviteDTO,
    UpdateProjectInviteDTO
)


class NotificationService:
    def __init__(self, uow: IUnitOfWork, registry: INotificationStrategyRegistry):
        self.uow = uow
        self.registry = registry

        #=====================================
        #          MAIN METHOD
        #=====================================

    async def get_all_notifications(self) -> List[NotificationDTO]:
        async with self.uow:
            notifications = await self.uow.notifications.get()
            response_notifications = []

            for notification in notifications:
                strategy = self.registry.get_strategy(notification.type)

                response_notifications.append(strategy.to_response_dto(notification))

            return response_notifications


    async def get_by_id(self, notification_id: uuid.UUID) -> NotificationDTO:
        async with self.uow:
            notification = await self.uow.notifications.get_by_id(notification_id)

            if not notification:
                raise ValueError(f"Notification with Id -: {notification_id} not found")

            strategy = self.registry.get_strategy(notification.type)

            return strategy.to_response_dto(notification)


    async def get_notifications_by_user(self, user_id: uuid.UUID,
                                       team_id: Optional[uuid.UUID],
                                       only_activate: bool = True
                                       ) -> List[NotificationDTO]:
        async with self.uow:
            notifications = await self.uow.notifications.get_all_by_user(user_id, team_id, only_activate)
            response_notifications = []

            for notification in notifications:
                strategy = self.registry.get_strategy(notification.type)

                response_notifications.append(strategy.to_response_dto(notification))

            return response_notifications


    async def create_notification(self, dto: CreateNotificationDTO) -> NotificationDTO:
        created_at = datetime.utcnow()
        id = uuid.uuid4()

        strategy = self.registry.get_strategy(dto.type)

        notification = strategy.create_notification(dto, id, created_at)

        async with self.uow:
            await self.uow.notifications.add(notification)

        dto_notification = strategy.to_response_dto(notification)

        return dto_notification


    async def update_notification(self, current_user: DomainUser, dto: UpdateNotificationDTO, id: uuid.UUID) -> NotificationDTO:
        async with self.uow:
            notification = await self.uow.notifications.get_by_id(id)

            if not notification:
                raise ValueError(f"Notification with Id -: {id} not found")

            if notification.sender_id != current_user.id:
                raise ValueError(f"You can change notification which was created by you")

            strategy = self.registry.get_strategy(notification.type)

            updated_notification = strategy.update_notification(notification, dto)

            dto_notification = strategy.to_response_dto(updated_notification)

        return dto_notification


    async def delete_notification(self, current_user: DomainUser, id: uuid.UUID) -> None:
        async with self.uow:
            notification = await self.uow.notifications.get_by_id(id)

            if not notification:
                raise ValueError(f"Notification with Id -: {id} not found")

            if notification.sender_id != current_user.id:
                raise ValueError(f"You can change notification which was created by you")


            await self.uow.notifications.delete(id)


            # =====================================
            #          ADDITIONAL METHOD
            # =====================================


