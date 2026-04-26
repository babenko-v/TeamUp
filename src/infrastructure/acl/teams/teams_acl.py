import uuid

from application.teams.services import TeamService
from application.projects.adapters import IProjectTeamServiceAdapter, ParticipantValidationContext


class TeamServiceACL(IProjectTeamServiceAdapter):
    def __init__(self, team_service: TeamService):
        self.team_service = team_service

    async def possibility_to_create_project(self, team_id: uuid.UUID, user_id: uuid.UUID) -> bool:
        team = await self.team_service.get_team_by_id(team_id)

        return team.is_owner_or_maintainer(user_id)

    async def get_participant_team_data(self, team_id: uuid.UUID) -> ParticipantValidationContext:
        team = await self.team_service.get_team_by_id(team_id, False)

        member_ids = {member.user_id for member in team.members}
        in_charge_ids = {
            member.user_id for member in team.members
            if team.is_the_person_in_charge(member.user_id)
        }

        return ParticipantValidationContext(
            team_name=team.name,
            member_ids=member_ids,
            in_charge_ids=in_charge_ids
        )



