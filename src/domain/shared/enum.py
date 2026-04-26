from enum import Enum

class TechnologyEnum(Enum):
    PYTHON = "Python"
    JAVASCRIPT = "JavaScript"
    REACT = "React"
    DOCKER = "Docker"


class DomainEventTopics(Enum):
    TEAM_INVITE_ACCEPTED = "team_invite_accepted"
    PROJECT_INVITE_ACCEPTED = "project_invite_accepted"