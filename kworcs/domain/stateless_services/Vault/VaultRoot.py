from enum import Enum, auto


class VaultRoot(Enum):
    TASK_ACTIVE = auto()
    TASK_COMPLETED = auto()
    KNOWLEDGEBASE = auto()