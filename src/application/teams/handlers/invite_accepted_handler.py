from domain.notification.event import TeamAddMemberEvent

from application.teams.services import TeamService
from application.shared.interfaces import IEventHandler
from domain.team.enum import TeamRoleEnum

class TeamInviteAcceptedHandler(IEventHandler):
    def __init__(self, team_service: TeamService):
        self.team_service = team_service

    async def handle(self, event: TeamAddMemberEvent):
        roles = {TeamRoleEnum(role) for role in event.roles}

        await self.team_service.add_member_from_event(
            team_id=event.team_id,
            user_id=event.user_id,
            roles=roles,
        )
