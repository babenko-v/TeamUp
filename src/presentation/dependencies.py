from typing import Type
import os

from fastapi import Depends
from dishka import Provider, Scope, provide, make_async_container, AnyOf
from dishka.integrations.fastapi import setup_dishka, FastapiProvider
from sqlalchemy.ext.asyncio import async_sessionmaker
from dotenv import load_dotenv

from domain.notification.enum import NotificationTypeEnum

from application.notifications.interfaces import INotificationStrategyRegistry
from application.notifications.strategies.implementation import (
    TextNotificationStrategy,
    TeamInviteStrategy,
    ProjectInviteStrategy
)
from application.notifications.strategies.registry import NotificationStrategyRegistry

from application.teams.handlers import TeamInviteAcceptedHandler
from application.projects.handlers import ProjectInviteAcceptedHandler
from application.notifications.handlers.team_role_operations import (
    NotificationTeamRoleAssignedHandler,
    NotificationTeamRoleRemovedHandler,
    NotificationTeamRolesSetHandler
)
from application.notifications.handlers.project_role_operations import (
    NotificationProjectRoleAssignedHandler,
    NotificationProjectRoleRemovedHandler,
    NotificationProjectRolesSetHandler
)

from application.auth.interfaces import ITokenService, IPasswordHasher
from application.auth.adapters import IAuthUserServiceAdapter
from application.auth.service import AuthService
from application.teams.services import TeamService
from application.uow.interfaces import IUnitOfWork
from application.projects.services import ProjectService
from application.users.services import UserService
from application.users.interfaces import IUserService, IUserRepository
from application.projects.interfaces import IProjectRepository
from application.projects.adapters import IProjectTeamServiceAdapter
from application.teams.interfaces import ITeamRepository
from application.desired_projects.interfaces import IDesiredProjectRepository
from application.notifications.interfaces import INotificationRepository
from application.broker.interfaces import IMessageBroker
from application.teams.adapters import ITeamNotificationServiceAdapter
from application.projects.adapters import IProjectNotificationServiceAdapter
from application.notifications.services import NotificationService
from application.desired_projects.services import DesiredProjectService
from application.search.project_adapter import IProjectSearchAdapter
from application.ai.ai_project_service import IProjectAIService
from application.ai.ai_project_service import AIProjectService


from infrastructure.auth.jwt import JWTService
from infrastructure.database.repositories.project_repo import ProjectRepository
from infrastructure.database.repositories.team_repo import TeamRepository
from infrastructure.database.repositories.user_repo import UserRepository
from infrastructure.database.repositories.desired_project_repo import DesiredProjectRepository
from infrastructure.database.repositories.notification_repo import NotificationRepository
from infrastructure.database.uow.uow import UnitOfWork
from infrastructure.database.session import async_session_maker
from infrastructure.auth.hashing import PasswordHasher
from infrastructure.broker.local_broker import QueueMessageBroker
from infrastructure.acl.notifications.notifications_acl import NotificationServerACL
from infrastructure.acl.users.users_acl import UserServiceACL
from infrastructure.ai.interfaces import IAIGateway
from infrastructure.ai.openai import OpenAIClientSettings
from infrastructure.ai.openai import OpenAIGateway
from infrastructure.search.qdrant import QdrantSettings, QdrantService
from infrastructure.search.interfaces import ISearchService
from infrastructure.search.adapters.project_adapter import ProjectSearchAdapter
from infrastructure.ai.adapters.project_service import ProjectAIAdapter

from presentation.security import AuthUserProvider



load_dotenv()

class DatabaseProvider(Provider):

    @provide(scope=Scope.APP)
    def get_engine_factory(self) -> async_sessionmaker:
        return async_session_maker

class MessageBrokerProvider(Provider):
    @provide(scope=Scope.APP)
    def get_message_broker(self) -> IMessageBroker:
        return QueueMessageBroker()

class AIProvider(Provider):

    @provide(scope=Scope.APP)
    def get_openai_settings(self) -> OpenAIClientSettings:
        return OpenAIClientSettings(
            model="gpt-5o",
            api_key=os.getenv("OPENAI_API_KEY"),
            timeout=90.0
        )

    @provide(scope=Scope.APP)
    def get_ai_gateway(self, settings: OpenAIClientSettings) -> IAIGateway:
        return OpenAIGateway(settings)

    @provide(scope=Scope.APP)
    def ai_project_adapter(self, openai_gateway: IAIGateway) -> IProjectAIService:
        return ProjectAIAdapter(openai_gateway)


    @provide(scope=Scope.APP)
    def ai_project_service(self, ai_service: IProjectAIService) -> AIProjectService:
        return AIProjectService(ai_service)

class SearchProvider(Provider):
    @provide(scope=Scope.APP)
    def get_qdrant_settings(self) -> QdrantSettings:
        return QdrantSettings(
            host=os.getenv("QDRANT_HOST"),
            port=int(os.getenv("QDRANT_PORT")),
        )

    @provide(scope=Scope.APP)
    def get_qdrant_service(self, settings: QdrantSettings, ai_service: IAIGateway) -> ISearchService:
        return QdrantService(settings=settings, ai_service=ai_service)

    @provide(scope=Scope.REQUEST)
    def get_project_search_adapter(self, search_service: ISearchService) -> IProjectSearchAdapter:
        return ProjectSearchAdapter(search_service=search_service)

class HandlersProvider(Provider):

    @provide(scope=Scope.REQUEST)
    def get_team_invite_handler(self, team_service: TeamService) -> TeamInviteAcceptedHandler:
        return TeamInviteAcceptedHandler(team_service)

    @provide(scope=Scope.REQUEST)
    def get_project_invite_handler(self, project_service: ProjectService) -> ProjectInviteAcceptedHandler:
        return ProjectInviteAcceptedHandler(project_service)

    @provide(scope=Scope.REQUEST)
    def get_notif_team_assign_role_handler(self, notif_service: NotificationService) \
            -> NotificationTeamRoleAssignedHandler:
        return NotificationTeamRoleAssignedHandler(notif_service)

    @provide(scope=Scope.REQUEST)
    def get_notif_team_remove_role_handler(self, notif_service: NotificationService) \
            -> NotificationTeamRoleRemovedHandler:
        return NotificationTeamRoleRemovedHandler(notif_service)

    @provide(scope=Scope.REQUEST)
    def get_notif_team_set_roles_handler(self, notif_service: NotificationService) \
            -> NotificationTeamRolesSetHandler:
        return NotificationTeamRolesSetHandler(notif_service)

    @provide(scope=Scope.REQUEST)
    def get_notif_project_assign_role_handler(self, notif_service: NotificationService) \
            -> NotificationProjectRoleAssignedHandler:
        return NotificationProjectRoleAssignedHandler(notif_service)

    @provide(scope=Scope.REQUEST)
    def get_notif_project_remove_role_handler(self, notif_service: NotificationService) \
            -> NotificationProjectRoleRemovedHandler:
        return NotificationProjectRoleRemovedHandler(notif_service)

    @provide(scope=Scope.REQUEST)
    def get_notif_project_set_roles_handler(self, notif_service: NotificationService) \
            -> NotificationProjectRolesSetHandler:
        return NotificationProjectRolesSetHandler(notif_service)


class AuthProvider(Provider):

    @provide(scope=Scope.APP)
    def get_token_service(self) -> ITokenService:
        return JWTService()

    @provide(scope=Scope.APP)
    def get_password_hasher(self) -> IPasswordHasher:
        return PasswordHasher()

    @provide(scope=Scope.REQUEST)
    def get_auth_service(
            self,
            token_service: ITokenService,
            user_acl: IAuthUserServiceAdapter,
            password_hasher: IPasswordHasher,
            uow: IUnitOfWork,
            ) -> AuthService:
        return AuthService(token_service=token_service,
                           uow=uow,
                           user_acl=user_acl,
                           password_hasher=password_hasher)


class UserProvider(Provider):

    @provide(scope=Scope.REQUEST)
    def get_user_repository(self) -> Type[IUserRepository]:
        return UserRepository

    @provide(scope=Scope.REQUEST)
    def get_user_service(self, uow: IUnitOfWork) -> UserService:
        return UserService(uow)

    @provide(scope=Scope.REQUEST)
    def get_user_service_acl(self, user_service: UserService) -> IAuthUserServiceAdapter:
        return UserServiceACL(user_service)


class TeamProvider(Provider):

    @provide(scope=Scope.REQUEST)
    def get_team_repository(self) -> Type[ITeamRepository]:
        return TeamRepository

    @provide(scope=Scope.REQUEST)
    def get_team_service(self,
                         uow: IUnitOfWork,
                         message_broker: IMessageBroker,
                         notif_acl: ITeamNotificationServiceAdapter
                         ) -> TeamService:
        return TeamService(uow=uow,
                           broker=message_broker,
                           notif_acl=notif_acl)


class ProjectProvider(Provider):

    @provide(scope=Scope.REQUEST)
    def get_project_repository(self) -> Type[IProjectRepository]:
        return ProjectRepository

    @provide(scope=Scope.REQUEST)
    def get_project_service(self,
                            uow: IUnitOfWork,
                            team_acl: IProjectTeamServiceAdapter,
                            notif_acl: IProjectNotificationServiceAdapter,
                            search_adapter: IProjectSearchAdapter,
                            message_broker: IMessageBroker
                            ) -> ProjectService:
        return ProjectService(uow=uow,
                              team_acl=team_acl,
                              notif_acl=notif_acl,
                              search_adapter=search_adapter,
                              broker=message_broker)

class DesiredProjectProvider(Provider):
    @provide(scope=Scope.REQUEST)
    def get_desired_project_repository(self) -> Type[IDesiredProjectRepository]:
        return DesiredProjectRepository

    @provide(scope=Scope.REQUEST)
    def get_desired_project_service(self, uow: IUnitOfWork) -> DesiredProjectService:
        return DesiredProjectService(uow=uow)


class NotificationProvider(Provider):

    @provide(scope=Scope.REQUEST)
    def get_notification_repository(self) -> Type[INotificationRepository]:
        return NotificationRepository

    @provide(scope=Scope.APP)
    def register_strategy(self) -> INotificationStrategyRegistry:
        text_notif_strategy = TextNotificationStrategy()
        team_invite_notif_strategy = TeamInviteStrategy()
        project_invite_notif_strategy = ProjectInviteStrategy()

        notif_strategy_register = NotificationStrategyRegistry()

        notif_strategy_register.register(NotificationTypeEnum.TEXT_MESSAGE, text_notif_strategy)
        notif_strategy_register.register(NotificationTypeEnum.TEAM_INVITE, team_invite_notif_strategy)
        notif_strategy_register.register(NotificationTypeEnum.PROJECT_INVITE, project_invite_notif_strategy)

        return notif_strategy_register

    @provide(scope=Scope.REQUEST)
    def notification_service(self,
                             uow: IUnitOfWork,
                             registry: INotificationStrategyRegistry,
                             broker: IMessageBroker) -> NotificationService:
        return NotificationService(uow, registry, broker)

    @provide(scope=Scope.REQUEST)
    def notification_acl_service(self,
                                 notif_service: NotificationService
                                 ) -> AnyOf[ITeamNotificationServiceAdapter, IProjectNotificationServiceAdapter]:
        return NotificationServerACL(notif_service)


class UOWProvider(Provider):

    @provide(scope=Scope.REQUEST)
    def get_uow(
            self,
            factory: async_sessionmaker,
            project_class: Type[IProjectRepository],
            team_class: Type[ITeamRepository],
            user_class: Type[IUserRepository],
            desired_proect_class: Type[IDesiredProjectRepository],
            notification_class: Type[INotificationRepository]
    ) -> IUnitOfWork:
        return UnitOfWork(session_factory=factory,
                          project_repo_class=project_class,
                          team_repo_class=team_class,
                          user_repo_class=user_class,
                          desired_project_repo_class=desired_proect_class,
                          notification_repo_class=notification_class)


container = make_async_container(
    FastapiProvider(),
    DatabaseProvider(),
    UOWProvider(),
    AuthProvider(),
    UserProvider(),
    TeamProvider(),
    ProjectProvider(),
    AuthUserProvider(),
    NotificationProvider(),
    MessageBrokerProvider(),
    HandlersProvider()
)


def init_dependencies(app) -> None:
    setup_dishka(container, app)





def get_token_service() -> ITokenService:
    return JWTService()

def get_password_hasher() -> IPasswordHasher:
    return PasswordHasher()

def get_uow() -> IUnitOfWork:
    return UnitOfWork(session_factory=async_session_maker)

def get_user_service(
    uow: IUnitOfWork = Depends(get_uow),
) -> IUserService:

    return UserService(uow)

def get_auth_service(
    token_service: ITokenService = Depends(get_token_service),
    uow: IUnitOfWork = Depends(get_uow),
    user_service: IUserService = Depends(get_user_service),
    password_hasher: IPasswordHasher = Depends(get_password_hasher),
) -> AuthService:

    return AuthService(token_service=token_service, uow=uow,
                       user_service=user_service, password_hasher=password_hasher)

def get_project_service(
    uow: IUnitOfWork = Depends(get_uow),
) -> ProjectService:

    return ProjectService(uow)