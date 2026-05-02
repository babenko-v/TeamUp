from domain.notification.enum import NotificationTypeEnum
from domain.notification.event import TeamRoleRemoveMemberEvent
from domain.team.enum import TeamRoleEnum

from application.notifications.services import NotificationService
from application.shared.interfaces import IEventHandler
from application.notifications.dto import CreateTextNotificationDTO

class NotificationTeamRoleRemovedHandler(IEventHandler):
    def __init__(self, notif_service: NotificationService):
        self.notif_service = notif_service

    async def handle(self, event: TeamRoleRemoveMemberEvent):
        removed_role = TeamRoleEnum(event.removed_role)

        text = f"Unfortunately, your role {removed_role.value} has been removed from the team - {event.user_id}."

        dto = CreateTextNotificationDTO(
            type=NotificationTypeEnum.TEXT_MESSAGE.value,
            recipient_id=event.user_id,
            text=text
        )

        await self.notif_service.create_notification(dto)



