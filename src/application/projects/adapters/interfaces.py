import uuid
from abc import ABC, abstractmethod

from application.projects.adapters import ParticipantValidationContext
from application.projects.adapters import BatchInviteParticipantsNotificationDTO

class IProjectTeamServiceAdapter(ABC):

    @abstractmethod
    async def possibility_to_create_project(self, team_id: uuid.UUID, user_id: uuid.UUID) -> bool:
        pass

    @abstractmethod
    async def get_participant_team_data(self, team_id: uuid.UUID) -> ParticipantValidationContext:
        pass


class IProjectNotificationServiceAdapter(ABC):
    @abstractmethod
    async def batch_create_invite_project_notification(self, notification: BatchInviteParticipantsNotificationDTO) -> None:
        pass
