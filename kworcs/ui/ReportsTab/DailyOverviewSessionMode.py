from enum import Enum


# class DailyOverviewSessionMode(Enum):
#     SESSION_DATA = "session_data"
#     ACTIVITY_SPAN = "activity_span"

class DailyOverviewSessionMode(Enum):
    SESSION = "session"
    INFERRED = "inferred"
    NONE = "none"