import uuid
from typing import List
from abc import ABC, abstractmethod

from application.shared.interfaces import IGenericRepository
from domain.notification.model import Notification

class INotificationRepository(IGenericRepository[Notification], ABC):

    @abstractmethod
    async def get_all_by_user(self, user_id: uuid.UUID, team_id: uuid.UUID, only_active: bool) -> List[Notification]:
        pass

    @abstractmethod
    async def is_already_exist_invite_notification(self, user_id: uuid.UUID, team_id: uuid.UUID) -> bool:
        pass
