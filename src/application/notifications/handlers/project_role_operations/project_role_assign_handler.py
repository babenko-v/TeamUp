from domain.notification.enum import NotificationTypeEnum
from domain.project.event import ProjectRoleAssignParticipantEvent
from domain.project.enum import ProjectParticipantRoleEnum

from application.notifications.services import NotificationService
from application.shared.interfaces import IEventHandler
from application.notifications.dto import CreateTextNotificationDTO

class NotificationProjectRoleAssignedHandler(IEventHandler):
    def __init__(self, notif_service: NotificationService):
        self.notif_service = notif_service

    async def handle(self, event: ProjectRoleAssignParticipantEvent):
        assigned_role = ProjectParticipantRoleEnum(event.assigned_role)

        text = f"Congratulation! You have assigned {assigned_role.value} from the project - {event.project_name}!"

        dto = CreateTextNotificationDTO(
            type=NotificationTypeEnum.TEXT_MESSAGE.value,
            recipient_id=event.user_id,
            text=text
        )

        await self.notif_service.create_notification(dto)



