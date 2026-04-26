from domain.notification.event import ProjectAddParticipantEvent
from domain.project.enum import ProjectParticipantRoleEnum

from application.shared.interfaces import IEventHandler
from application.projects.services import ProjectService

class ProjectInviteAcceptedHandler(IEventHandler):
    def __init__(self, project_service: ProjectService):
        self.project_service = project_service

    async def handle(self, event: ProjectAddParticipantEvent):
        roles = {ProjectParticipantRoleEnum(role) for role in event.roles}

        await self.project_service.add_member_to_project_from_event(
            team_id=event.team_id,
            project_id=event.project_id,
            user_id=event.user_id,
            added_by_user_id=event.sender_id,
            roles=roles
        )