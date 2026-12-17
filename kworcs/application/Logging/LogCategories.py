from enum import Enum


class LogCategory(str, Enum):
    GENERAL = "general"
    EVENT = "event"
    INPUT = "input"
    OUTPUT = "output"
    STATE = "state"
    ALGORITHM = "algorithm"
    PERSISTENCE = "persistence"
    PERFORMANCE = "performance"
    LIFECYCLE = "lifecycle"
    NORMAL = "normal"