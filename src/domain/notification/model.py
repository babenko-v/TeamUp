import uuid
from datetime import datetime
from typing import Optional, Set

from domain.notification.enum import (
    NotificationTypeEnum,
    NotificationStatusEnum,
    InviteNotificationStatusEnumResolutionEnum
)

from domain.shared.model import AggregateRoot

from domain.shared.enum import DomainEventTopics

from domain.project.enum import ProjectParticipantRoleEnum
from domain.team.enum import TeamRoleEnum

from domain.shared.exception import (
    IncorrectOperationException,
    InvalidDataException
)

from domain.notification.event import TeamAddMemberEvent, ProjectAddParticipantEvent

class Notification(AggregateRoot):
    def __init__(
        self,
        id: uuid.UUID,
        recipient_id: uuid.UUID,
        sender_id: uuid.UUID,
        created_at: datetime,
        updated_at: datetime,
        is_read: bool = False,
        status: NotificationStatusEnum = NotificationStatusEnum.ACTIVE,
    ):
        super().__init__()
        
        self.id = id
        self.recipient_id = recipient_id
        self.sender_id = sender_id
        self.created_at = created_at
        self.updated_at = updated_at
        self.is_read = is_read
        self.status = status
        self._type: NotificationTypeEnum

    @property
    def type(self) -> NotificationTypeEnum:
        return self._type

    def archive(self):
        self.status = NotificationStatusEnum.ARCHIVED

    def revoke(self):
        self.status = NotificationStatusEnum.REVOKED

    def mark_as_read(self):
        if self.is_read:
            raise ValueError("Notification is already read.")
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
            roles: Set[TeamRoleEnum],  # ТІЛЬКИ командні ролі!
            resolution_status: InviteNotificationStatusEnumResolutionEnum = InviteNotificationStatusEnumResolutionEnum.PENDING,
            **kwargs
    ):
        super().__init__(**kwargs)
        self._type = NotificationTypeEnum.TEAM_INVITE
        self.team_id = team_id
        self.resolution_status = resolution_status

        self._validate_and_set_roles(roles)

    def _validate_and_set_roles(self, roles: Set[TeamRoleEnum]):
        if not roles:
            raise InvalidDataException("Team invite must contain at least one role.")
        if not all(isinstance(role, TeamRoleEnum) for role in roles):
            raise InvalidDataException("Invalid roles for Team Invite.")

        self.roles = roles

    def update(
            self,
            recipient_id: Optional[uuid.UUID] = None,
            new_status: Optional[NotificationStatusEnum] = None,
            new_team_id: Optional[uuid.UUID] = None,
            **kwargs
    ):

        super().update(recipient_id=recipient_id, **kwargs)

        if new_team_id:
            if new_team_id == self.team_id:
                raise ValueError("Team id cannot be the same as team_id.")
            self.team_id = new_team_id

    def accept(self):
        if self.status != NotificationStatusEnum.ACTIVE:
            raise IncorrectOperationException("Cannot accept an inactive invite.")
        if self.resolution_status != InviteNotificationStatusEnumResolutionEnum.PENDING:
            raise IncorrectOperationException(f"Invite is already {self.resolution_status.value}.")

        event = TeamAddMemberEvent(
            event_id = uuid.uuid4(),
            topic = DomainEventTopics.TEAM_INVITE_ACCEPTED,
            team_id = self.team_id,
            user_id = self.recipient_id,
            sender_id= self.sender_id,
            roles = {role.value for role in self.roles}
        )

        self.register_event(event)

        self.resolution_status = InviteNotificationStatusEnumResolutionEnum.ACCEPTED
        self.mark_as_read()

    def reject(self):
        if self.status != NotificationStatusEnum.ACTIVE:
            raise IncorrectOperationException("Cannot reject an inactive invite.")
        if self.resolution_status != InviteNotificationStatusEnumResolutionEnum.PENDING:
            raise IncorrectOperationException(f"Invite is already {self.resolution_status.value}.")

        self.resolution_status = InviteNotificationStatusEnumResolutionEnum.REJECTED
        self.mark_as_read()


class ProjectInviteNotification(Notification):
    def __init__(
            self,
            project_id: uuid.UUID,
            team_id: uuid.UUID,
            roles: Set[ProjectParticipantRoleEnum],
            resolution_status: InviteNotificationStatusEnumResolutionEnum = InviteNotificationStatusEnumResolutionEnum.PENDING,
            **kwargs
    ):
        super().__init__(**kwargs)
        self._type = NotificationTypeEnum.PROJECT_INVITE
        self.project_id = project_id
        self.team_id = team_id
        self.resolution_status = resolution_status

        self._validate_and_set_roles(roles)

    def _validate_and_set_roles(self, roles: Set[ProjectParticipantRoleEnum]):
        if not roles:
            raise InvalidDataException("Project invite must contain at least one role.")
        if not all(isinstance(role, ProjectParticipantRoleEnum) for role in roles):
            raise InvalidDataException("Invalid roles for Project Invite.")

        self.roles = roles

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
            self.project_id = new_project_id

    def accept(self):
        if self.status != NotificationStatusEnum.ACTIVE:
            raise IncorrectOperationException("Cannot accept an inactive invite.")
        if self.resolution_status != InviteNotificationStatusEnumResolutionEnum.PENDING:
            raise IncorrectOperationException(f"Invite is already {self.resolution_status.value}.")

        event = ProjectAddParticipantEvent(
            event_id = uuid.uuid4(),
            topic = DomainEventTopics.PROJECT_INVITE_ACCEPTED,
            team_id = self.team_id,
            project_id = self.project_id,
            user_id = self.recipient_id,
            sender_id = self.sender_id,
            roles={role.value for role in self.roles}
        )

        self.register_event(event)

        self.resolution_status = InviteNotificationStatusEnumResolutionEnum.ACCEPTED
        self.mark_as_read()

    def reject(self):
        if self.status != NotificationStatusEnum.ACTIVE:
            raise IncorrectOperationException("Cannot reject an inactive invite.")
        if self.resolution_status != InviteNotificationStatusEnumResolutionEnum.PENDING:
            raise IncorrectOperationException(f"Invite is already {self.resolution_status.value}.")

        self.resolution_status = InviteNotificationStatusEnumResolutionEnum.REJECTED
        self.mark_as_read()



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
                roles_id=specific_data["roles_id"],
                resolution_status=specific_data["resolution_status"],
                **base_data
            )

        elif type == NotificationTypeEnum.PROJECT_INVITE:
            return ProjectInviteNotification(
                team_id=specific_data["team_id"],
                project_id=specific_data.get("project_id"),
                roles_id=specific_data["roles_id"],
                resolution_status=specific_data["resolution_status"],
                **base_data
            )


        raise ValueError(f"Unknown notification type: {type}")