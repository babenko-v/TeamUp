import uuid
from datetime import datetime

from application.notifications.interfaces import INotificationStrategy
from domain.notification.model import Notification, ProjectInviteNotification

from application.notifications.dto import (
    CreateProjectInviteDTO,
    UpdateProjectInviteDTO,
    ProjectInviteNotificationDTO
)


class ProjectInviteStrategy(INotificationStrategy):

    def create_notification(self, dto: CreateProjectInviteDTO, new_id: uuid.UUID,
                      created_at: datetime) -> ProjectInviteNotification:
        return ProjectInviteNotification(
            id=new_id,
            recipient_id=dto.recipient_id,
            sender_id=dto.sender_id,
            created_at=created_at,
            project_id=dto.project_id,
            team_id=dto.team_id,
            roles=set(dto.roles)
        )

    def update_notification(self, notification: Notification, dto: UpdateProjectInviteDTO) -> ProjectInviteNotification:
        if not isinstance(notification, ProjectInviteNotification):
            raise ValueError("Type mismatch: expected ProjectInviteNotification")
        update_dict = dto.model_dump(exclude_unset=True)
        notification.update(**update_dict)

        return notification


    def to_response_dto(self, notification: ProjectInviteNotification) -> ProjectInviteNotificationDTO:
        return ProjectInviteNotificationDTO(
            id=notification.id,
            recipient_id=notification.recipient_id,
            sender_id=notification.sender_id,
            created_at=notification.created_at,
            is_read=notification.is_read,
            status=notification.status,
            type=notification.type,
            project_id=notification.project_id,
            team_id=notification.team_id,
            roles=list(notification.roles),
            resolution_status=notification.resolution_status
        )