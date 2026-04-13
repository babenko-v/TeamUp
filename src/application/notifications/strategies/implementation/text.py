import uuid
from datetime import datetime

from application.notifications.interfaces import INotificationStrategy

from domain.notification.model import Notification, TextNotification

from application.notifications.dto import (
    CreateTextNotificationDTO,
    UpdateTextNotificationDTO,
    TextNotificationDTO
)

class TextNotificationStrategy(INotificationStrategy):

    def create_notification(self, dto: CreateTextNotificationDTO, new_id: uuid.UUID,
                      created_at: datetime) -> TextNotification:
        return TextNotification(
            id=new_id,
            recipient_id=dto.recipient_id,
            sender_id=dto.sender_id,
            created_at=created_at,
            text=dto.text
        )

    def update_notification(self, notification: Notification, dto: UpdateTextNotificationDTO) -> TextNotification:
        if not isinstance(notification, TextNotification):
            raise ValueError("Type mismatch: expected TextNotification")

        update_dict = dto.model_dump(exclude_unset=True)
        notification.update(**update_dict)

        return notification

    def to_response_dto(self, notification: TextNotification) -> TextNotificationDTO:
        return TextNotificationDTO(
            id=notification.id,
            recipient_id=notification.recipient_id,
            sender_id=notification.sender_id,
            created_at=notification.created_at,
            is_read=notification.is_read,
            status=notification.status,
            type=notification.type,
            text=notification.text
        )