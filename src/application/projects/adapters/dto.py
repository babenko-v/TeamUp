import uuid
from typing import List

from pydantic import BaseModel

from domain.team.enum import TeamRoleEnum

class ParticipantValidationContext(BaseModel):
    team_name: str
    member_ids: set[uuid.UUID]
    in_charge_ids: set[uuid.UUID]

    def is_member(self, user_id: uuid.UUID) -> bool:
        return user_id in self.member_ids

    def is_in_charge(self, user_id: uuid.UUID) -> bool:
        return user_id in self.in_charge_ids


class InvitedMemberToProjectDTO(BaseModel):
    recipient_id: uuid.UUID
    sender_id: uuid.UUID
    roles: List[TeamRoleEnum]

class BatchInviteParticipantsNotificationDTO(BaseModel):
    team_id: uuid.UUID
    project_id: uuid.UUID
    invited_members: List[InvitedMemberToProjectDTO]
