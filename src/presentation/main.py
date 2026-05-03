from contextlib import asynccontextmanager
import asyncio

from dishka import AsyncContainer
from fastapi import FastAPI

from domain.shared.enum import DomainEventTopics

from presentation.dependencies import init_dependencies, container
from presentation.auth.router import router as auth_router
from presentation.projects.router import router as project_router
from presentation.exception_handlers import setup_exception_handlers

from application.broker.interfaces import IMessageBroker
from infrastructure.broker.setup import create_dishka_consumer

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


async def start_broker_consumer(app_container: AsyncContainer) -> asyncio.Task:

    message_broker = await app_container.get(IMessageBroker)

    message_broker.subscribe(
        topic=DomainEventTopics.TEAM_INVITE_ACCEPTED.value,
        handler=create_dishka_consumer(app_container, TeamInviteAcceptedHandler),
    )
    message_broker.subscribe(
        topic=DomainEventTopics.PROJECT_INVITE_ACCEPTED.value,
        handler=create_dishka_consumer(app_container, ProjectInviteAcceptedHandler),
    )
    message_broker.subscribe(
        topic=DomainEventTopics.TEAM_MEMBER_ASSIGN_ROLE.value,
        handler=create_dishka_consumer(app_container, NotificationTeamRoleAssignedHandler),
    )
    message_broker.subscribe(
        topic=DomainEventTopics.TEAM_MEMBER_REMOVE_ROLE.value,
        handler=create_dishka_consumer(app_container, NotificationTeamRoleRemovedHandler),
    )
    message_broker.subscribe(
        topic=DomainEventTopics.TEAM_MEMBER_SET_ROLES.value,
        handler=create_dishka_consumer(app_container, NotificationTeamRolesSetHandler),
    )
    message_broker.subscribe(
        topic=DomainEventTopics.PROJECT_PARTICIPANT_ASSIGN_ROLE.value,
        handler=create_dishka_consumer(app_container, NotificationProjectRoleAssignedHandler),
    )
    message_broker.subscribe(
        topic=DomainEventTopics.PROJECT_PARTICIPANT_REMOVE_ROLE.value,
        handler=create_dishka_consumer(app_container, NotificationProjectRoleRemovedHandler),
    )
    message_broker.subscribe(
        topic=DomainEventTopics.PROJECT_PARTICIPANT_SET_ROLES.value,
        handler=create_dishka_consumer(app_container, NotificationProjectRolesSetHandler),
    )

    worker_task = asyncio.create_task(message_broker.start_worker())
    return worker_task


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Starting app...")

    worker_task = await start_broker_consumer(container)

    yield

    print("Stopping app, stopping all processes...")

    worker_task.cancel()
    try:
        await worker_task
    except asyncio.CancelledError:
        print("Broker worker is successfully stopped")

    await container.close()
    print("Dishka container is closed")


app = FastAPI(
    title="TeamUp endpoint",
    prefix="/api/v1",
    lifespan=lifespan
)

init_dependencies(app)

setup_exception_handlers(app)
app.include_router(auth_router)
app.include_router(project_router)


@app.get("/")
def health_check():
    return {"message": "I am alive. Welcome to the app!"}