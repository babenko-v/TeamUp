from abc import ABC, abstractmethod

from application.shared.interfaces import IEventHandler

from domain.shared.event import BaseDomainEvent


class IMessageBroker(ABC):

    @abstractmethod
    def subscribe(self, topic: str, handler: IEventHandler):
        pass

    @abstractmethod
    async def publish(self, topic: str, event: BaseDomainEvent):
        pass

