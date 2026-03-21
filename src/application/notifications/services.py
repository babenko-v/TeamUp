import uuid
from typing import List, Optional

from domain.notification.model import (
    Notification,
    TextNotification,
    TeamInviteNotification,
    ProjectInviteNotification,
)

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
        #          ADDITIONAL METHOD
        #=====================================

    def _mapping_to_dto(self, notification: Notification) -> NotificationDTO:

        base_data = {
            "id": notification.id,
            "recipient_id": notification.recipient_id,
            "sender_id": notification.sender_id,
            "created_at": notification.created_at,
            "updated_at": notification.created_at,
            "is_read": notification.is_read,
            "status": notification.status,
            "type": notification.type
        }

        match notification:
            case TextNotification():
                return TextNotificationDTO(
                    **base_data,
                    text=notification.text
                )

            case TeamInviteNotification():
                return TeamInviteNotificationDTO(
                    **base_data,
                    team_id=notification.team_id,
                    roles=list(notification.roles),
                    resolution_status=notification.resolution_status
                )

            case ProjectInviteNotification():
                return ProjectInviteNotificationDTO(
                    **base_data,
                    project_id=notification.project_id,
                    team_id=notification.team_id,
                    roles=list(notification.roles),
                    resolution_status=notification.resolution_status
                )

            case _:
                raise ValueError(f"Unknown domain notification type: {type(notification)}")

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




