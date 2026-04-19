from typing import List

from domain.shared.event import BaseDomainEvent

class AggregateRoot:

    def __init__(self):
        self._domain_events: List[BaseDomainEvent] = []

    @property
    def domain_events(self) -> List[BaseDomainEvent]:
        return self._domain_events

    def register_event(self, event: BaseDomainEvent) -> None:
        self._domain_events.append(event)

    def clear_events(self) -> None:
        self._domain_events.clear()