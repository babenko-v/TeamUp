from typing import Set
import uuid
from dataclasses import dataclass

from domain.shared.event import BaseDomainEvent

@dataclass
class TeamAddMemberEvent(BaseDomainEvent):
    event_id: uuid.UUID
    team_id: uuid.UUID
    user_id: uuid.UUID
    roles: Set[str]
