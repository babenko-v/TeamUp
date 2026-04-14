import uuid
from typing import List
from abc import ABC, abstractmethod
from datetime import datetime

from application.shared.interfaces import IGenericRepository
from domain.notification.model import Notification
from domain.notification.enum import NotificationTypeEnum

from application.notifications.dto import (
    BaseCreateNotificationDTO,
    BaseUpdateNotificationDTO,
    NotificationDTO
)

class INotificationRepository(IGenericRepository[Notification], ABC):

    @abstractmethod
    async def get_all_by_user(self, user_id: uuid.UUID, team_id: uuid.UUID, only_active: bool) -> List[Notification]:
        pass

    @abstractmethod
    async def is_already_exist_invite_notification(self, user_id: uuid.UUID, team_id: uuid.UUID) -> bool:
        pass

class INotificationStrategy(ABC):

    @abstractmethod
    def create_notification(self, dto: BaseCreateNotificationDTO, new_id: uuid.UUID, created_at: datetime) -> Notification:
        pass

    @abstractmethod
    def update_notification(self, notification: Notification, dto: BaseUpdateNotificationDTO) -> Notification:
        pass

    @abstractmethod
    def to_response_dto(self, notification: Notification) -> NotificationDTO:
        pass


class INotificationStrategyRegistry(ABC):

    @abstractmethod
    def register(self, notif_type: NotificationTypeEnum, strategy: INotificationStrategy) -> None:
        pass

    @abstractmethod
    def get_strategy(self, notif_type: NotificationTypeEnum) -> INotificationStrategy:
        pass
