from typing import List
import uuid
from dataclasses import dataclass

from domain.shared.event import BaseDomainEvent

from domain.shared.enum import DomainEventTopics


@dataclass
class ProjectRoleAssignParticipantEvent(BaseDomainEvent):
    event_id: uuid.UUID
    topic: DomainEventTopics
    project_name: str
    user_id: uuid.UUID
    assigned_role: str


@dataclass
class ProjectRoleRemoveParticipantEvent(BaseDomainEvent):
    event_id: uuid.UUID
    topic: DomainEventTopics
    project_name: str
    user_id: uuid.UUID
    removed_role: str


@dataclass
class ProjectRoleSetParticipantEvent(BaseDomainEvent):
    event_id: uuid.UUID
    topic: DomainEventTopics
    project_name: str
    user_id: uuid.UUID
    new_roles: List[str]
