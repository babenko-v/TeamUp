from domain.notification.enum import NotificationTypeEnum
from domain.notification.event import TeamRoleAssignMemberEvent
from domain.team.enum import TeamRoleEnum

from application.notifications.services import NotificationService
from application.shared.interfaces import IEventHandler
from application.notifications.dto import CreateTextNotificationDTO

class NotificationTeamRoleAssignedHandler(IEventHandler):
    def __init__(self, notif_service: NotificationService):
        self.notif_service = notif_service

    async def handle(self, event: TeamRoleAssignMemberEvent):
        assigned_role = TeamRoleEnum(event.assigned_role)

        text = f"Congratulation! You have assigned {assigned_role.value} from the team - {event.team_name}!"

        dto = CreateTextNotificationDTO(
            type=NotificationTypeEnum.TEXT_MESSAGE.value,
            recipient_id=event.user_id,
            text=text
        )

        await self.notif_service.create_notification(dto)



