from typing import List
import uuid
from dataclasses import dataclass

from domain.shared.event import BaseDomainEvent

from domain.shared.enum import DomainEventTopics


@dataclass
class TeamRoleAssignMemberEvent(BaseDomainEvent):
    event_id: uuid.UUID
    topic: DomainEventTopics
    team_name: str
    user_id: uuid.UUID
    assigned_role: str


@dataclass
class TeamRoleRemoveMemberEvent(BaseDomainEvent):
    event_id: uuid.UUID
    topic: DomainEventTopics
    team_name: str
    user_id: uuid.UUID
    removed_role: str


@dataclass
class TeamRoleSetMemberEvent(BaseDomainEvent):
    event_id: uuid.UUID
    topic: DomainEventTopics
    team_name: str
    user_id: uuid.UUID
    new_roles: List[str]
