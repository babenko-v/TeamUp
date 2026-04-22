import asyncio
from typing import Dict, List

from domain.shared.event import BaseDomainEvent

from application.shared.interfaces import IEventHandler
from application.broker.interfaces import IMessageBroker


class QueueMessageBroker(IMessageBroker):
    def __init__(self):
        self._queue = asyncio.Queue()
        self._subscribers: Dict[str, List[IEventHandler]] = {}
        self._worker_task = None

    async def publish(self, topic: str, event: BaseDomainEvent) -> None:

        await self._queue.put((topic, event))
        print(f"Broker successfully published event with {topic}")

    def subscribe(self, topic: str, handler: IEventHandler) -> None:
        if topic not in self._subscribers:
            self._subscribers[topic] = []

        self._subscribers[topic].append(handler)
        print(f"Handler successfully added, topic - {topic}")


    async def start_worker(self) -> None:

        while True:
            topic, event = await self._queue.get()

            try:
                handlers = self._subscribers.get(topic, [])
                for handler in handlers:
                    await handler.handle(event)

            except Exception as e:
                print(f"Error handling event: {e}")
            finally:
                self._queue.task_done()

    async def stop_worker(self) -> None:
        if self._worker_task:
            self._worker_task.cancel()
            self._worker_task = None

