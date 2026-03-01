from enum import Enum

class NotificationTypeEnum(Enum):
    TEAM_INVITE = "team_invite"
    PROJECT_INVITE = "project_invite"
    TEXT_MESSAGE = "text"

class NotificationStatusEnum(Enum):
    ARCHIVED = "Archived"
    ARRIVED = "Arrived"
    REVOKED = "Revoked"
    ACTIVE = "Active"

class InviteNotificationStatusEnumResolutionEnum(Enum):
    PENDING = "Pending"
    ACCEPTED = "Accepted"
    REJECTED = "Rejected"