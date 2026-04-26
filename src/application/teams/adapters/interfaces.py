from abc import ABC, abstractmethod

from application.teams.adapters import InviteNotificationDTO


class ITeamNotificationServiceAdapter(ABC):

    @abstractmethod
    async def create_invite_team_notification(self, notification: InviteNotificationDTO) -> None:
        pass
