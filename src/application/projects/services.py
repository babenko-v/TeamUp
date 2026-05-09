import uuid
from typing import List, Set, Optional

from application.projects.dto import (
    ProjectCreateDTO,
    ProjectUpdateDTO,
    ProjectDTO,
    BatchRemoveParticipantsDTO,
    BatchAddParticipantsDTO,
    SetProjectRolesDTO,
    RevokeProjectRoleDTO,
    AssignProjectRoleDTO,
    SetTechnologiesDTO,
    RemoveTechnologyDTO,
    AddTechnologyDTO,
    SearchProjectDTO
)

from application.projects.adapters import (
    BatchInviteParticipantsNotificationDTO,
    InvitedMemberToProjectDTO,

    IProjectNotificationServiceAdapter,
    IProjectTeamServiceAdapter
)

from domain.project.model import Project as DomainProject
from domain.user.model import User as DomainUser
from domain.project.enum import ProjectParticipantRoleEnum, StatusProjectEnum

from application.uow.interfaces import IUnitOfWork

from application.shared.exceptions import (
    NotFoundException,
    AccessDeniedException,
    ValidationException
)

from application.projects.exceptions import (
    TooManyParticipationException,
    TooManyProjectsException,
    UserIsAlreadyParticipantProjectException,
)

from application.search.project_adapter import IProjectSearchAdapter

from application.broker.interfaces import IMessageBroker



class ProjectService:
    def __init__(self,
                 uow: IUnitOfWork,
                 team_acl: IProjectTeamServiceAdapter,
                 notif_acl: IProjectNotificationServiceAdapter,
                 search_adapter: IProjectSearchAdapter,
                 broker: IMessageBroker
                 ):

        self.uow = uow
        self.team_acl = team_acl
        self.notif_acl = notif_acl
        self.search_adapter = search_adapter
        self.broker = broker

        self.MAX_AMOUNT_OF_PARTICIPANTS_PER_TEAM = 5
        self.MAX_AMOUNT_OF_PROJECT_PER_TEAM = 10

            # ==============================================
            #               SUPPORT METHODS
            # ==============================================

    async def _get_project_and_check_permissions(
            self, project_id: uuid.UUID, user_id: uuid.UUID, required_role: List[ProjectParticipantRoleEnum] | ProjectParticipantRoleEnum = None
    ) -> DomainProject:

        added_by_user = await self.uow.users.get_by_id(user_id)
        if not added_by_user:
            raise NotFoundException(f"User {user_id} not found")

        project = await self.uow.projects.get_by_id(project_id)
        if not project:
            raise NotFoundException(f"Project {project_id} not found")

        participant = project.get_participant(user_id)
        if not participant:
            raise AccessDeniedException("User is not a participant of this project")

        elif required_role and required_role not in participant.roles:
            raise AccessDeniedException(f"User requires {required_role} to perform this action")

        return project

    async def _publish_domain_events(self, project: DomainProject):
        for event in project.domain_events:
            print(f"Sending event in broker to topic - {event.topic.value}")

            await self.broker.publish(
                topic=event.topic.value,
                event=event
            )

        project.clear_events()

            # ==============================================
            #                DEFAULT METHODS
            # ==============================================

    async def get_all_projects(self) -> List[ProjectDTO]:
        async with self.uow:
            projects = await self.uow.projects.get()
            return [ProjectDTO.from_domain(projects) for projects in projects]

    async def get_project_by_id(self, project_id: uuid.UUID) -> Optional[ProjectDTO]:
        async with self.uow:
            project = await self.uow.projects.get_by_id(project_id)
            if not project:
                raise NotFoundException("Project not found")
            return ProjectDTO.from_domain(project)

    async def get_project_by_name(self, name: str) -> Optional[ProjectDTO]:
        async with self.uow:
            project = await self.uow.projects.get_project_by_name(name)
            if not project:
                raise NotFoundException(f"Project with name '{name}' not found")
            return ProjectDTO.from_domain(project)

    async def get_projects_by_user(self, user_id: uuid.UUID) -> Optional[List[ProjectDTO]]:
        async with self.uow:
            projects = await self.uow.projects.get_by_user(user_id)
            if not projects:
                raise NotFoundException(f"Information about projects' user - {user_id} not found")
            return [ProjectDTO.from_domain(project) for project in projects]


    async def create_project(self, current_user: DomainUser, project_data: ProjectCreateDTO) -> ProjectDTO:
        async with self.uow:

            can_create_team = await self.team_acl.possibility_to_create_project(project_data.team_id, current_user.id)

            if not can_create_team:
                raise AccessDeniedException("You must be a team member to create a project")

            count_of_projects_team = await self.uow.projects.count_project_for_team(project_data.team_id)
            if count_of_projects_team > self.MAX_AMOUNT_OF_PROJECT_PER_TEAM:
                raise TooManyProjectsException("You achieved max amount of projects in this team")

            if await self.uow.projects.exists_project_by_name(project_data.name):
                raise ValidationException(f"Project with name '{project_data.name}' already exists")

            new_project = DomainProject(
                id=uuid.uuid4(),
                name=project_data.name,
                description=project_data.description,
                duration=project_data.duration,
                logo=project_data.logo,
                url_project=project_data.url_project,
                team_id=project_data.team_id,
                manager_id=current_user.id,
                initial_stack_technologies=project_data.initial_stack_technologies,
                status=StatusProjectEnum.ACTIVE
            )

            await self.uow.projects.add(new_project)

            dto_project = ProjectDTO.from_domain(new_project)

        await self.search_adapter.index_project(new_project)

        return dto_project

    async def update_project(self, current_user: DomainUser, project_id: uuid.UUID,
                             update_data: ProjectUpdateDTO) -> ProjectDTO:
        async with self.uow:
            project = await self._get_project_and_check_permissions(
                project_id, current_user.id, required_role=ProjectParticipantRoleEnum.MANAGER
            )

            if update_data.name and update_data.name != project.name:
                if await self.uow.projects.exists_project_by_name(update_data.name):
                    raise ValidationException("Project name already exists")

            update_dict = update_data.model_dump(exclude_unset=True)
            project.update(**update_dict)

            await self.uow.projects.update(project)

            dto_project = ProjectDTO.from_domain(project)

        if update_data.description or update_data.status:
            await self.search_adapter.index_project(project)

        return dto_project

    async def delete_project(self, project_id: uuid.UUID, current_user: DomainUser):
        async with self.uow:
            project = await self._get_project_and_check_permissions(
                project_id, current_user.id, required_role=ProjectParticipantRoleEnum.MANAGER
            )

            await self.uow.projects.delete(project_id)

        await self.search_adapter.delete_record_project([project_id])



    async def add_technology(self, dto: AddTechnologyDTO, current_user: DomainUser):
        async with self.uow:
            project = await self._get_project_and_check_permissions(
                dto.project_id, current_user.id, required_role=ProjectParticipantRoleEnum.MANAGER
            )

            project.add_technology(dto.technology)
            await self.uow.projects.update(project)

    async def remove_technology(self, dto: RemoveTechnologyDTO, current_user: DomainUser):
        async with self.uow:
            project = await self._get_project_and_check_permissions(
                dto.project_id, current_user.id, required_role=ProjectParticipantRoleEnum.MANAGER
            )

            project.remove_technology(dto.technology)
            await self.uow.projects.update(project)

    async def set_technologies(self, dto: SetTechnologiesDTO, current_user: DomainUser):
        async with self.uow:
            project = await self._get_project_and_check_permissions(
                dto.project_id, current_user.id, required_role=ProjectParticipantRoleEnum.MANAGER
            )

            project.set_technologies(dto.technologies)
            await self.uow.projects.update(project)


                            #### MANAGING PARTICIPANT'S ROLES ####

    async def assign_role_to_participant(self, project_id: uuid.UUID, dto: AssignProjectRoleDTO,
                                         current_user: DomainUser):
        async with self.uow:
            project = await self._get_project_and_check_permissions(
                project_id, current_user.id, required_role=ProjectParticipantRoleEnum.MANAGER
            )

            project.assign_role_to_participant(dto.user_id, dto.role_to_assign)
            await self.uow.projects.update(project)

        await self.uow.projects.update(project)

    async def revoke_role_from_participant(self, project_id: uuid.UUID, dto: RevokeProjectRoleDTO,
                                           current_user: DomainUser):
        async with self.uow:
            project = await self._get_project_and_check_permissions(
                project_id, current_user.id, required_role=ProjectParticipantRoleEnum.MANAGER
            )

            project.revoke_role_from_participant(dto.user_id, dto.role_to_revoke)
            await self.uow.projects.update(project)

        await self.uow.projects.update(project)

    async def set_participant_roles(self, project_id: uuid.UUID, dto: SetProjectRolesDTO, current_user: DomainUser):
        async with self.uow:
            project = await self._get_project_and_check_permissions(
                project_id, current_user.id, required_role=ProjectParticipantRoleEnum.MANAGER
            )

            project.set_participant_roles(dto.user_id, dto.roles)
            await self.uow.projects.update(project)

            await self.uow.projects.update(project)


                            #### MANAGING PARTICIPANT ####

    async def add_participants_batch(self, dto: BatchAddParticipantsDTO, current_user: DomainUser):

        async with self.uow:
            project = await self._get_project_and_check_permissions(
                dto.project_id, current_user.id, required_role=ProjectParticipantRoleEnum.MANAGER
            )

            team_context = await self.team_acl.get_participant_team_data(project.team_id)

            participant_ids = [item.user_id for item in dto.participants]
            users_dict = await self.uow.users.get_by_ids(participant_ids)

            for item in dto.participants:
                user_to_add = users_dict.get(item.user_id)
                if not user_to_add:
                    raise NotFoundException(f"User {item.user_id} not found")

                if not team_context.is_member(user_to_add.id):
                    raise ValidationException(
                        f"User {user_to_add.username} is not a member of the team '{team_context.name}'"
                    )

                if not team_context.is_in_charge(user_to_add.id):
                    count_participation_user = await self.uow.projects.count_project_for_member(item.user_id, project.team_id)
                    if count_participation_user > self.MAX_AMOUNT_OF_PARTICIPANTS_PER_TEAM:
                        raise TooManyParticipationException(f"Team member cannot be a participant of more than {self.MAX_AMOUNT_OF_PARTICIPANTS_PER_TEAM} project.")


                project.add_participant(user_to_add.id, item.roles)

            await self.uow.projects.update(project)

    async def remove_participants_batch(self, dto: BatchRemoveParticipantsDTO, current_user: DomainUser):
        async with self.uow:
            project = await self._get_project_and_check_permissions(
                dto.project_id, current_user.id
            )

            is_manager = False

            participant = project.get_participant(current_user.id)
            if participant and ProjectParticipantRoleEnum.MANAGER in participant.roles:
                is_manager = True

            for user_id_to_remove in dto.user_ids:
                is_leaving_myself = user_id_to_remove == current_user.id

                if not is_manager and not is_leaving_myself:
                    raise AccessDeniedException(
                        f"You are not allowed to remove user {user_id_to_remove}. Only Managers can remove others."
                    )

                project.remove_participant(user_id_to_remove)

            await self.uow.projects.update(project)


            # ==============================================
            #         SPECIAL METHOD FOR DOMAIN EVENT
            # ==============================================

    async def invite_participants_batch(self, dto: BatchAddParticipantsDTO, current_user: DomainUser):
        async with self.uow:
            project = await self._get_project_and_check_permissions(
                dto.project_id, current_user.id, required_role=ProjectParticipantRoleEnum.MANAGER
            )

            team_context = await self.team_acl.get_participant_team_data(project.team_id)

            participant_ids = [item.user_id for item in dto.participants]
            users_dict = await self.uow.users.get_by_ids(participant_ids)

        for item in dto.participants:
            user_to_add = users_dict.get(item.user_id)
            if not user_to_add:
                raise NotFoundException(f"User {item.user_id} not found")

            if not team_context.is_member(user_to_add.id):
                raise ValidationException(
                    f"User {user_to_add.username} is not a member of the team '{team_context.name}'"
                )

            if project.get_participant(user_to_add.id):
                raise UserIsAlreadyParticipantProjectException(f"User {user_to_add.id} is already a participant of this project.")

        invited_users_dto = [InvitedMemberToProjectDTO(
            recipient_id=user_info.user_id,
            sender_id=current_user.id,
            roles=user_info.roles,
        ) for user_info in dto.participants]

        batch_invite_users_dto = BatchInviteParticipantsNotificationDTO(
            team_id=project.team_id,
            project_id=project.id,
            invited_users_dto=invited_users_dto,
        )

        await self.notif_acl.batch_create_invite_project_notification(batch_invite_users_dto)


    async def add_member_to_project_from_event(self,
                                               team_id: uuid.UUID,
                                               project_id: uuid.UUID,
                                               user_id: uuid.UUID,
                                               added_by_user_id: uuid.UUID,
                                               roles: Set[ProjectParticipantRoleEnum]):
        async with self.uow:
            project = await self._get_project_and_check_permissions(
                project_id, added_by_user_id, required_role=ProjectParticipantRoleEnum.MANAGER
            )

            team_context = await self.team_acl.get_participant_team_data(team_id)

            if not team_context.is_member(user_id):
                raise ValidationException(
                    f"User {user_id} is not a member of the team '{team_context.name}'"
                )

            if not team_context.is_in_charge(user_id):
                count_participation_user = await self.uow.projects.count_project_for_member(user_id,
                                                                                            project.team_id)
                if count_participation_user > self.MAX_AMOUNT_OF_PARTICIPANTS_PER_TEAM:
                    raise TooManyParticipationException(
                        f"Team member cannot be a participant of more than {self.MAX_AMOUNT_OF_PARTICIPANTS_PER_TEAM} project.")

            user = await self.uow.users.get_by_id(user_id)
            if not user:
                raise NotFoundException(f"User {user_id} not found")

            if project.get_participant(user_id):
                raise UserIsAlreadyParticipantProjectException(
                    f"User {user_id} is already a participant of this project.")

            if not project.is_active:
                raise ValidationException("Project has not been active.")

            project.add_participant(user_id, roles)

            await self.uow.projects.update(project)


            # ==============================================
            #                 OTHERS METHODS
            # ==============================================

    async def search_projects(self, dto: SearchProjectDTO) -> List[ProjectDTO]:
        projects_ids = await self.search_adapter.search_project(
            customer_request=dto.customer_request,
            limit=dto.amount_projects,
            only_active=dto.is_active,
        )
        async with self.uow:
            projects = await self.uow.projects.get_by_ids(projects_ids)

            if not projects:
                return []

            output_order_list = []

            for id in projects_ids:
                if id in projects:
                    output_order_list.append(projects[id])

            return [ProjectDTO.from_domain(projects) for projects in projects]





