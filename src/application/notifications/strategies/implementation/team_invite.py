import uuid
from datetime import datetime

from application.notifications.interfaces import INotificationStrategy

from domain.notification.model import Notification, TeamInviteNotification

from application.notifications.dto import (
    CreateTeamInviteDTO,
    UpdateTeamInviteDTO,
    TeamInviteNotificationDTO
)


class TeamInviteStrategy(INotificationStrategy):

    def create_notification(self, dto: CreateTeamInviteDTO, new_id: uuid.UUID,
                      created_at: datetime) -> TeamInviteNotification:
        return TeamInviteNotification(
            id=new_id,
            recipient_id=dto.recipient_id,
            sender_id=dto.sender_id,
            created_at=created_at,
            team_id=dto.team_id,
            roles=set(dto.roles)
        )

    def update_notification(self, notification: Notification, dto: UpdateTeamInviteDTO) -> TeamInviteNotification:
        if not isinstance(notification, TeamInviteNotification):
            raise ValueError("Type mismatch: expected TeamInviteNotification")
        update_dict = dto.model_dump(exclude_unset=True)
        notification.update(**update_dict)

        return notification


    def to_response_dto(self, notification: TeamInviteNotification) -> TeamInviteNotificationDTO:
        return TeamInviteNotificationDTO(
            id=notification.id,
            recipient_id=notification.recipient_id,
            sender_id=notification.sender_id,
            created_at=notification.created_at,
            is_read=notification.is_read,
            status=notification.status,
            type=notification.type,
            team_id=notification.team_id,
            roles=list(notification.roles),
            resolution_status=notification.resolution_status
        )