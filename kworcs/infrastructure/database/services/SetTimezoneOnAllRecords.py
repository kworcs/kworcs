from dataclasses import dataclass
import logging

from kworcs.infrastructure.database.repositories.AbsenceRepo import AbsenceRepo
from kworcs.infrastructure.database.repositories.DayBoundedAbsenceRepo import DayBoundedAbsenceRepo
from kworcs.infrastructure.database.repositories.DayBoundedSessionRepo import DayBoundedSessionRepo
from kworcs.infrastructure.database.repositories.DayBoundedTimeEntryRepo import DayBoundedTimeEntryRepo
from kworcs.infrastructure.database.repositories.DayBoundedTimeboxRepo import DayBoundedTimeboxRepo
from kworcs.infrastructure.database.repositories.SessionRepo import SessionRepo
from kworcs.infrastructure.database.repositories.TemporalRepo import TemporalRepo
from kworcs.infrastructure.database.repositories.TimeEntryRepo import TimeEntryRepo
from kworcs.infrastructure.database.repositories.TimeboxRepo import TimeboxRepo

logger = logging.getLogger(__name__)


@dataclass
class SetTimezoneOnAllRecords:
    session_repo: SessionRepo
    absence_repo: AbsenceRepo
    db_session_repo: DayBoundedSessionRepo
    db_absence_repo: DayBoundedAbsenceRepo
    timebox_repo: TimeboxRepo
    time_entry_repo: TimeEntryRepo
    db_timebox_repo: DayBoundedTimeboxRepo
    db_time_entry_repo: DayBoundedTimeEntryRepo

    def __post_init__(self):
        self.logger = logging.getLogger(__name__)

    def execute(self, new_timezone_id : int) -> None:
        for repo in [
            self.session_repo,
            self.absence_repo,
            self.db_session_repo,
            self.db_absence_repo,
            self.timebox_repo,
            self.time_entry_repo,
            self.db_timebox_repo,
            self.db_time_entry_repo,
        ]:
            if not isinstance(repo, TemporalRepo):
                ValueError(f"Error, repository {repo.__class__.__name__} is not a TemporalRepo")
            repo.set_timezone_id_on_all_records(new_timezone_id)