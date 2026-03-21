from typing import Dict

from domain.notification.enum import NotificationTypeEnum
from application.notifications.interfaces import INotificationStrategy, INotificationStrategyRegistry

class NotificationStrategyRegistry(INotificationStrategyRegistry):
    def __init__(self):
        self._strategies: Dict[NotificationTypeEnum, INotificationStrategy] = {}

    def register(self, notif_type: NotificationTypeEnum, strategy: INotificationStrategy) -> None:
        if notif_type in self._strategies:
            raise ValueError(f"Strategy for {notif_type} is already registered.")
        self._strategies[notif_type] = strategy

    def get_strategy(self, notif_type: NotificationTypeEnum) -> INotificationStrategy:
        strategy = self._strategies.get(notif_type)
        if not strategy:
            raise ValueError(f"No strategy registered for notification type: {notif_type}")
        return strategy