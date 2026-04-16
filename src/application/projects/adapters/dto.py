import uuid

from pydantic import BaseModel

class ParticipantValidationContext(BaseModel):
    team_name: str
    member_ids: set[uuid.UUID]
    in_charge_ids: set[uuid.UUID]

    def is_member(self, user_id: uuid.UUID) -> bool:
        return user_id in self.member_ids

    def is_in_charge(self, user_id: uuid.UUID) -> bool:
        return user_id in self.in_charge_ids