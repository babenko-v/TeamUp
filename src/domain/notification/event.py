from typing import Set, List
import uuid
from dataclasses import dataclass

from domain.shared.event import BaseDomainEvent

from domain.shared.enum import DomainEventTopics

@dataclass
class TeamAddMemberEvent(BaseDomainEvent):
    event_id: uuid.UUID
    topic: DomainEventTopics
    team_id: uuid.UUID
    user_id: uuid.UUID
    sender_id: uuid.UUID
    roles: Set[str]

@dataclass
class ProjectAddParticipantEvent(BaseDomainEvent):
    event_id: uuid.UUID
    topic: DomainEventTopics
    team_id: uuid.UUID
    project_id: uuid.UUID
    user_id: uuid.UUID
    sender_id: uuid.UUID
    roles: Set[str]
