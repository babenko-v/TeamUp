import uuid
from datetime import datetime
from typing import Optional

from domain.notification.enum import NotificationTypeEnum

class Notification:
    def __init__(
        self,
        id: uuid.UUID,
        recipient_id: uuid.UUID,
        sender_id: uuid.UUID,
        created_at: datetime,
        updated_at: datetime,
        is_read: bool = False
    ):
        self.id = id
        self.recipient_id = recipient_id
        self.sender_id = sender_id
        self.created_at = created_at
        self.updated_at = updated_at
        self.is_read = is_read
        self._type: NotificationTypeEnum

    @property
    def type(self) -> NotificationTypeEnum:
        return self._type

    def mark_as_read(self):
        if self.is_read:
            return
        self.is_read = True


class TextNotification(Notification):
    def __init__(self, text: str, **kwargs):
        super().__init__(**kwargs)
        self.text = text
        self._type = NotificationTypeEnum.TEXT_MESSAGE


class TeamInviteNotification(Notification):
    def __init__(
            self,
            team_id: uuid.UUID,
            project_id: Optional[uuid.UUID],
            role_id: int,
            **kwargs
    ):
        super().__init__(**kwargs)
        self.team_id = team_id
        self.project_id = project_id
        self.role_id = role_id
        self._type = NotificationTypeEnum.TEAM_INVITE


class NotificationFactory:
    @staticmethod
    def reconstitute(
            type: NotificationTypeEnum,
            base_data: dict,
            specific_data: dict
    ) -> Notification:

        if type == NotificationTypeEnum.TEXT_MESSAGE:
            return TextNotification(
                text=specific_data["text_body"],
                **base_data
            )

        elif type == NotificationTypeEnum.TEAM_INVITE:
            return TeamInviteNotification(
                team_id=specific_data["team_id"],
                project_id=specific_data.get("project_id"),
                role_id=specific_data["role_id"],
                **base_data
            )

        raise ValueError(f"Unknown notification type: {type}")