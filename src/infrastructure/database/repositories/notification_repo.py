import uuid
from typing import List, Optional
from sqlalchemy import select, delete, desc, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from infrastructure.database.models.notifications import (
    Notification as DBNotification,
    NotificationType as DBNotificationType,
    NotificationStatus as DBNotificationStatus
)

from domain.notification.model import (
    Notification,
    TextNotification,
    TeamInviteNotification,
    ProjectInviteNotification,
    NotificationFactory
)

from domain.notification.enum import (
    NotificationTypeEnum,
    NotificationStatusEnum,
    InviteNotificationStatusEnumResolutionEnum
)

from domain.team.enum import TeamRoleEnum
from domain.project.enum import ProjectParticipantRoleEnum

from application.notifications.interfaces import INotificationRepository


class NotificationRepository(INotificationRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    def _to_domain(self, db_obj: DBNotification) -> Notification:

        notif_type = NotificationTypeEnum(db_obj.type.name)
        lifecycle_status = NotificationStatusEnum(db_obj.status.name)

        base_data = {
            "id": db_obj.id,
            "recipient_id": db_obj.recipient_id,
            "sender_id": db_obj.sender_id,
            "created_at": db_obj.created_at,
            "is_read": db_obj.is_read,
            "status": lifecycle_status
        }

        payload = db_obj.payload

        return NotificationFactory.reconstitute(notif_type, base_data, payload)

        # if notif_type == NotificationTypeEnum.TEXT_MESSAGE:
        #     return TextNotification(
        #         text=payload.get("text", ""),
        #         **base_data
        #     )
        #
        # elif notif_type == NotificationTypeEnum.TEAM_INVITE:
        #     return TeamInviteNotification(
        #         team_id=uuid.UUID(payload["team_id"]),
        #         roles={TeamRoleEnum(r) for r in payload.get("roles", [])},
        #         resolution_status=InviteNotificationStatusEnumResolutionEnum(
        #             payload.get("resolution_status", "Pending")),
        #         **base_data
        #     )
        #
        # elif notif_type == NotificationTypeEnum.PROJECT_INVITE:
        #     return ProjectInviteNotification(
        #         project_id=uuid.UUID(payload["project_id"]),
        #         team_id=uuid.UUID(payload["team_id"]),
        #         roles={ProjectParticipantRoleEnum(r) for r in payload.get("roles", [])},
        #         resolution_status=InviteNotificationStatusEnumResolutionEnum(
        #             payload.get("resolution_status", "Pending")),
        #         **base_data
        #     )
        #
        # else:
        #     raise ValueError(f"Unknown notification type in DB: {db_obj.type.name}")


    async def _mapper_db_notification_from_domain(
            self,
            db_notification: DBNotification,
            domain_notification: Notification
    ) -> None:

        db_notification.recipient_id = domain_notification.recipient_id
        db_notification.sender_id = domain_notification.sender_id
        db_notification.is_read = domain_notification.is_read

        if hasattr(domain_notification, 'created_at') and domain_notification.created_at:
            db_notification.created_at = domain_notification.created_at

        if domain_notification.type:
            db_notification.type_id = await self._get_type_id_by_name(domain_notification.type.value)

        if domain_notification.status:
            db_notification.lifecycle_status_id = await self._get_status_id_by_name(
                domain_notification.status.value)

        db_notification.payload = self._extract_payload(domain_notification)


    async def _get_type_id_by_name(self, name: str) -> int:
        stmt = select(DBNotificationType.id).where(DBNotificationType.name == name)
        result = await self.session.execute(stmt)
        type_id = result.scalar_one_or_none()
        if type_id is None:
            raise ValueError(f"Notification type '{name}' not found")
        return type_id

    async def _get_status_id_by_name(self, name: str) -> int:
        stmt = select(DBNotificationStatus.id).where(DBNotificationStatus.name == name)
        result = await self.session.execute(stmt)
        status_id = result.scalar_one_or_none()
        if status_id is None:
            raise ValueError(f"Notification status '{name}' not found")
        return status_id


    def _extract_payload(self, notification: Notification) -> dict:
        payload = {}

        if isinstance(notification, TextNotification):
            payload["text"] = notification.text

        elif isinstance(notification, TeamInviteNotification):
            payload["team_id"] = str(notification.team_id)
            payload["resolution_status"] = notification.resolution_status.value
            payload["roles"] = [role.value for role in notification.roles]

        elif isinstance(notification, ProjectInviteNotification):
            payload["project_id"] = str(notification.project_id)
            payload["team_id"] = str(notification.team_id)
            payload["resolution_status"] = notification.resolution_status.value
            payload["roles"] = [role.value for role in notification.roles]

        return payload



    async def get(self) -> List[Notification]:
        stmt = (
            select(DBNotification)
            .options(
                selectinload(DBNotification.type),
                selectinload(DBNotification.lifecycle_status)
            )
            .order_by(desc(DBNotification.created_at))
        )


        result = await self.session.execute(stmt)
        return [self._to_domain(row) for row in result.scalars().all()]


    async def get_by_id(self, notification_id: uuid.UUID) -> Optional[Notification]:
        stmt = (
            select(DBNotification)
            .where(DBNotification.id == notification_id)
            .options(
                selectinload(DBNotification.type),
                selectinload(DBNotification.lifecycle_status)
            )
        )
        result = await self.session.execute(stmt)
        db_obj = result.scalar_one_or_none()

        if not db_obj:
            return None

        return self._to_domain(db_obj)

    async def get_all_by_user(
            self,
            user_id: uuid.UUID,
            team_id: Optional[uuid.UUID] = None,
            only_active: bool = True
    ) -> List[Notification]:

        stmt = (
            select(DBNotification)
            .where(DBNotification.recipient_id == user_id)
            .options(
                selectinload(DBNotification.type),
                selectinload(DBNotification.lifecycle_status)
            )
            .order_by(desc(DBNotification.created_at))
        )

        if team_id is not None:
            stmt = stmt.where(
                DBNotification.payload['team_id'].astext == str(team_id)
            )

        if only_active:
            active_status_id = await self._get_status_id_by_name(NotificationStatusEnum.ACTIVE.value)
            stmt = stmt.where(DBNotification.lifecycle_status_id == active_status_id)

        result = await self.session.execute(stmt)
        return [self._to_domain(row) for row in result.scalars().all()]


    async def add(self, notification: Notification) -> None:
        db_obj = DBNotification(id=notification.id)
        await self._mapper_db_notification_from_domain(db_obj, notification)
        self.session.add(db_obj)


    async def update(self, notification: Notification) -> None:
        stmt = (
            select(DBNotification)
            .where(DBNotification.id == notification.id)
            .options(
                selectinload(DBNotification.type),
                selectinload(DBNotification.lifecycle_status)
            )
        )
        result = await self.session.execute(stmt)
        db_obj = result.scalar_one_or_none()

        if not db_obj:
            raise ValueError(f"Notification {notification.id} not found")

        await self._mapper_db_notification_from_domain(db_obj, notification)


    async def delete(self, notification_id: uuid.UUID) -> None:
        stmt = delete(DBNotification).where(DBNotification.id == notification_id)
        await self.session.execute(stmt)

    async def is_already_exist_invite_notification(self, user_id: uuid.UUID,
                                                   team_id: Optional[uuid.UUID] = None,
                                                   only_active: bool = True) -> bool:
        stmt = (
            select(func.count())
            .where(DBNotification.recipient_id == user_id)
            .options(
                selectinload(DBNotification.type),
                selectinload(DBNotification.lifecycle_status)
            )
            .order_by(desc(DBNotification.created_at))
        )

        if team_id is not None:
            stmt = stmt.where(
                DBNotification.payload['team_id'].astext == str(team_id)
            )

        if only_active:
            active_status_id = await self._get_status_id_by_name(NotificationStatusEnum.ACTIVE.value)
            stmt = stmt.where(DBNotification.lifecycle_status_id == active_status_id)

        result = await self.session.execute(stmt)
        return result.scalar()