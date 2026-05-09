import uuid
from typing import List, Optional

from sqlalchemy import select, delete, func, exists
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from application.teams.interfaces import ITeamRepository
from domain.team.model import Team as DomainTeam, TeamMember as DomainTeamMember
from domain.team.enum import TeamRoleEnum

from infrastructure.database.models import (
    TeamMember as DBTeamMember,
    Team as DBTeam,
    TeamRole as DBTeamRole
)


class TeamRepository(ITeamRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    def _to_domain(self, db_team: DBTeam) -> DomainTeam:
        domain_members = {}

        for db_member in db_team.team_member:
            role_enum = TeamRoleEnum(db_member.role_id)

            if db_member.user_id not in domain_members:
                domain_members[db_member.user_id] = DomainTeamMember(
                    user_id=db_member.user_id,
                    roles={role_enum}
                )
            else:
                domain_members[db_member.user_id].roles.add(role_enum)

        return DomainTeam._reconstitute(
            id=db_team.id,
            name=db_team.name,
            description=db_team.description,
            logo=db_team.logo,
            members=domain_members
        )


    def _mapper_db_team_from_domain(self, db_team: DBTeam, domain_team: DomainTeam) -> None:
        db_team.name = domain_team.name
        db_team.description = domain_team.description
        db_team.logo = domain_team.logo

        if domain_team.members:
            current_members_map = {
                (member.user_id, member.role_id): member for member in db_team.team_member
            }

            target_members = set()
            for user_id, domain_member in domain_team.members.items():
                for role in domain_member.roles:
                    target_members.add((user_id, role.value))

            new_db_members = []


            for (user_id, role_id), db_member in current_members_map.items():
                if (user_id, role_id) in target_members:
                    new_db_members.append(db_member)

            for (user_id, role_id) in target_members:
                if (user_id, role_id) not in current_members_map:
                    new_db_members.append(
                        DBTeamMember(
                            team_id=db_team.id,
                            user_id=user_id,
                            role_id=role_id
                        )
                    )

            db_team.team_member = new_db_members


    async def get(self) -> List[DomainTeam]:
        stmt_teams = (
            select(DBTeam)
            .options(selectinload(DBTeam.team_member))
        )
        result = await self.session.execute(stmt_teams)
        db_teams = result.scalars().all()
        return [self._to_domain(db_team) for db_team in db_teams]


    async def get_by_id(self, team_id: uuid.UUID) -> Optional[DomainTeam]:
        stmt_teams = (
            select(DBTeam)
            .where(DBTeam.id == team_id)
            .options(
                selectinload(DBTeam.team_member).selectinload(DBTeamMember.role),
                selectinload(DBTeam.team_member).selectinload(DBTeamMember.user)
            )
        )
        result = await self.session.execute(stmt_teams)
        db_team = result.scalar_one_or_none()
        return self._to_domain(db_team) if db_team else None


    async def get_team_by_name(self, team_name: str) -> Optional[DomainTeam]:
        stmt_teams = (
            select(DBTeam)
            .where(DBTeam.name == team_name)
            .options(
                selectinload(DBTeam.team_member).selectinload(DBTeamMember.role),
                selectinload(DBTeam.team_member).selectinload(DBTeamMember.user)
            )
        )
        result = await self.session.execute(stmt_teams)
        db_team = result.scalar_one_or_none()
        return self._to_domain(db_team) if db_team else None


    async def get_by_user(self, user_id: uuid.UUID) -> List[DomainTeam]:
        stmt = (
            select(DBTeam)
            .where(DBTeam.user_id == user_id)
            .options(selectinload(DBTeam.team_member))
        )

        result = await self.session.execute(stmt)
        return [self._to_domain(t) for t in result.scalars().all()]


    async def add(self, domain_team: DomainTeam) -> DomainTeam:
        db_team = DBTeam(id=domain_team.id)
        db_team.team_member = []

        self._mapper_db_team_from_domain(db_team, domain_team)
        self.session.add(db_team)
        return domain_team


    async def update(self, team_data: DomainTeam) -> None:
        stmt = (
            select(DBTeam)
            .where(DBTeam.id == team_data.id)
            .options(selectinload(DBTeam.team_member))
        )
        result = await self.session.execute(stmt)
        db_team = result.scalar_one_or_none()

        if not db_team:
            raise ValueError(f"Team with id {team_data.id} does not exist")

        self._mapper_db_team_from_domain(db_team, team_data)


    async def delete(self, team_id: uuid.UUID) -> None:
        stmt_teams = delete(DBTeam).where(DBTeam.id == team_id)
        await self.session.execute(stmt_teams)


    async def is_user_owner_any_team(self, user_id: uuid.UUID) -> bool:
        stmt_teams = select(
            select(DBTeamMember)
            .where(
                DBTeamMember.user_id == user_id,
                DBTeamMember.role_id == TeamRoleEnum.OWNER.value
            ).exists()
        )
        result = await self.session.execute(stmt_teams)
        return result.scalar()


    async def exists_team_by_name(self, team_name: str) -> bool:
        stmt_teams = select(
            select(DBTeam.id).where(DBTeam.name == team_name).exists()
        )
        result = await self.session.execute(stmt_teams)
        return result.scalar()


    async def count_teams_for_member(self, user_id: uuid.UUID) -> int:
        stmt_teams = (
            select(func.count(DBTeamMember.team_id))
            .where(DBTeamMember.user_id == user_id)
        )
        result = await self.session.execute(stmt_teams)
        return result.scalar_one()