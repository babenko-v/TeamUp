from enum import Enum

class NotificationTypeEnum(Enum):
    TEAM_INVITE = "team_invite"
    TEXT_MESSAGE = "text"

class NotificationStatusEnum(Enum):
    ARCHIVED = "Archived"
    ARRIVED = "Arrived"
    REVOKED = "Revoked"
    ACTIVE = "Active"