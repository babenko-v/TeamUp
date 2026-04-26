from application.notifications.services import NotificationService
from application.notifications.dto import CreateTeamInviteDTO, CreateProjectInviteDTO

from domain.notification.enum import NotificationTypeEnum

from application.teams.adapters import ITeamNotificationServiceAdapter, InviteNotificationDTO

from application.projects.adapters import IProjectNotificationServiceAdapter, BatchInviteParticipantsNotificationDTO


class NotificationServerACL(ITeamNotificationServiceAdapter, IProjectNotificationServiceAdapter):
    def __init__(self, notification_service: NotificationService):
        self.notif_service =  notification_service

    async def create_invite_team_notification(self, dto: InviteNotificationDTO):
        invitation_notification_dto = CreateTeamInviteDTO(
            team_id=dto.team_id,
            roles=dto.roles,
            recipient_id=dto.recipient_id,
            sender_id=dto.sender_id,
            type=NotificationTypeEnum.TEAM_INVITE.value,
        )

        await self.notif_service.create_notification(invitation_notification_dto)


    async def batch_create_invite_project_notification(self, dto: BatchInviteParticipantsNotificationDTO):
        for invited_user in dto.invited_members:
            invitation_notification_dto = CreateProjectInviteDTO(
                project_id=dto.project_id,
                team_id=dto.team_id,
                roles=invited_user.roles,
                recipient_id=invited_user.recipient_id,
                sender_id=invited_user.sender_id,
                type=NotificationTypeEnum.PROJECT_INVITE.value,
            )

            await self.notif_service.create_notification(invitation_notification_dto)




