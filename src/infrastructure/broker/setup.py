from typing import Type

from dishka import AsyncContainer

from application.shared.interfaces import IEventHandler

def create_dishka_consumer(container: AsyncContainer, handler_class: Type[IEventHandler]):

    async def wrapper(event):
        async with container() as request_container:
            handler = await request_container.get(handler_class)

            await handler.handle(event)

    return wrapper