from domain.notification.enum import NotificationTypeEnum
from domain.project.event import ProjectRoleSetParticipantEvent
from domain.project.enum import ProjectParticipantRoleEnum

from application.notifications.services import NotificationService
from application.shared.interfaces import IEventHandler
from application.notifications.dto import CreateTextNotificationDTO

class NotificationProjectRolesSetHandler(IEventHandler):
    def __init__(self, notif_service: NotificationService):
        self.notif_service = notif_service

    async def handle(self, event: ProjectRoleSetParticipantEvent):
        new_roles = [ProjectParticipantRoleEnum(role) for role in event.new_roles]

        text = f"Your roles in project - {event.project_name} have changed. Now your list of roles is {[role.value for role in  new_roles]}"

        dto = CreateTextNotificationDTO(
            type=NotificationTypeEnum.TEXT_MESSAGE.value,
            recipient_id=event.user_id,
            text=text
        )

        await self.notif_service.create_notification(dto)

