import uuid
from datetime import datetime
from typing import Optional, List

from domain.notification.enum import NotificationTypeEnum, NotificationStatusEnum

class Notification:
    def __init__(
        self,
        id: uuid.UUID,
        recipient_id: uuid.UUID,
        sender_id: uuid.UUID,
        created_at: datetime,
        updated_at: datetime,
        is_read: bool = False,
        status: NotificationStatusEnum = NotificationStatusEnum.ACTIVE.value,
    ):
        self.id = id
        self.recipient_id = recipient_id
        self.sender_id = sender_id
        self.created_at = created_at
        self.updated_at = updated_at
        self.is_read = is_read
        self.status = status,
        self._type: NotificationTypeEnum

    @property
    def type(self) -> NotificationTypeEnum:
        return self._type

    def mark_as_read(self):
        if self.is_read:
            ValueError("Notification is already read.")
        self.is_read = True

    def change_recipient(self, new_recipient_id: uuid.UUID):

        if self.is_read:
            raise ValueError("Cannot change recipient of an already read notification.")

        self.recipient_id = new_recipient_id

    def update(self, recipient_id: Optional[uuid.UUID] = None,
               new_status: Optional[NotificationStatusEnum] = None,
               **kwargs):

        if recipient_id:
            self.change_recipient(recipient_id)

        if new_status:
            if self.status in [NotificationStatusEnum.REVOKED.value, NotificationStatusEnum.ARCHIVED.value]:
                raise ValueError("Cannot change status of an already archived notification.")
            self.status = new_status

        self.updated_at = datetime.utcnow()



class TextNotification(Notification):
    def __init__(self, text: str, **kwargs):
        super().__init__(**kwargs)
        self.text = text
        self._type = NotificationTypeEnum.TEXT_MESSAGE

    def update_text(self, new_text: str):

        if len(new_text.strip()) < 1:
            raise ValueError("Notification text cannot be empty.")

        if len(new_text.strip()) > 10000:
            raise ValueError("Notification text cannot be longer than 10000 characters.")

        self.text = new_text

    def update(
            self,
            recipient_id: Optional[uuid.UUID] = None,
            new_status: Optional[NotificationStatusEnum] = None,
            text: Optional[str] = None,
            **kwargs
    ):

        super().update(recipient_id=recipient_id,
                       new_status=new_status,
                       **kwargs)


        if text is not None:
            self.update_text(text)


class TeamInviteNotification(Notification):
    def __init__(
            self,
            team_id: uuid.UUID,
            project_id: Optional[uuid.UUID],
            roles_id: List[int],
            **kwargs
    ):
        super().__init__(**kwargs)
        self.team_id = team_id
        self.project_id = project_id
        self.roles_id = roles_id
        self._type = NotificationTypeEnum.TEAM_INVITE


    def update(
            self,
            recipient_id: Optional[uuid.UUID] = None,
            new_status: Optional[NotificationStatusEnum] = None,
            new_project_id: Optional[uuid.UUID] = None,
            **kwargs
    ):

        super().update(recipient_id=recipient_id, **kwargs)

        if new_project_id:
            if new_project_id == self.project_id:
                raise ValueError("Project id cannot be the same as team_id.")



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
                roles_id=specific_data["roles_id"],
                **base_data
            )

        raise ValueError(f"Unknown notification type: {type}")