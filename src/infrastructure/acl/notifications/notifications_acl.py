from application.notifications.services import NotificationService
from application.notifications.dto import CreateTeamInviteDTO

from domain.notification.enum import NotificationTypeEnum

from application.teams.adapters import ITeamNotificationServiceAdapter, InviteNotificationDTO


class NotificationServerACL(ITeamNotificationServiceAdapter):
    def __init__(self, notification_service: NotificationService):
        self.notif_service =  notification_service

    async def create_invite_notification(self, dto: InviteNotificationDTO):
        invitation_notification_dto = CreateTeamInviteDTO(
            team_id=dto.team_id,
            roles=dto.roles,
            recipient_id=dto.recipient_id,
            sender_id=dto.sender_id,
            type=NotificationTypeEnum.TEAM_INVITE.value,
        )

        await self.notif_service.create_notification(invitation_notification_dto)
