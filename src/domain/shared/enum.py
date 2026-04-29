from enum import Enum

class TechnologyEnum(Enum):
    PYTHON = "Python"
    JAVASCRIPT = "JavaScript"
    REACT = "React"
    DOCKER = "Docker"


class DomainEventTopics(Enum):
    TEAM_INVITE_ACCEPTED = "team_invite_accepted"
    PROJECT_INVITE_ACCEPTED = "project_invite_accepted"

    TEAM_MEMBER_ASSIGN_ROLE = "team_member_assign_role"
    TEAM_MEMBER_REMOVE_ROLE = "team_member_remove_role"
    TEAM_MEMBER_SET_ROLE = "team_member_set_role"