import uuid
from typing import List, Optional

from pydantic import BaseModel

from domain.team.enum import TeamRoleEnum


class InviteNotificationDTO(BaseModel):
    recipient_id: uuid.UUID
    sender_id: uuid.UUID
    team_id: uuid.UUID
    roles: List[TeamRoleEnum]

