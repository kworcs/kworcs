from dataclasses import dataclass
import logging

from kworcs.domain.stateful_services.TimeboxManager import TimeboxManager
from kworcs.domain.stateless_services.temporal_normalisation.ResetTemporalNormalisationPeriodsAndMetrics import \
    ResetTemporalNormalisationPeriodsAndMetrics
from kworcs.infrastructure.config.AppConfig import AppConfig
from kworcs.infrastructure.database.repositories.TimeEntryRepo import TimeEntryRepo
from kworcs.infrastructure.database.repositories.TimeboxRepo import TimeboxRepo

logger = logging.getLogger(__name__)


@dataclass
class DatabasePatchService:
    timebox_manager: TimeboxManager
    timebox_repo: TimeboxRepo
    time_entry_repo: TimeEntryRepo
    reset_tn : ResetTemporalNormalisationPeriodsAndMetrics
    app_config : AppConfig

    def __post_init__(self):
        self.logger = logging.getLogger(__name__)

    def execute(self) -> None:
        self.logger.info("Running database repair...")

        missing_task_id_deletion_count = self._delete_time_entries_without_task_id()
        missing_time_zone_count = self._set_missing_timezone(self.app_config.time_zone)
        deleted_bad_time_entries = self._delete_simply_bad(843, 1017)

        if missing_task_id_deletion_count >0 or missing_time_zone_count >0 or deleted_bad_time_entries >0: self.reset_tn.execute()

        self.logger.info(
            "Database patch complete. "
            "----------------------------"
            "Deleted %d invalid time entries with missing task_id, "
            "Missing_time_zone_count: %d, "
            "deleted_bad_time_entries: %d, ",
            missing_task_id_deletion_count, missing_time_zone_count, deleted_bad_time_entries,
        )

    # ------------------------------------------------------------------
    def _delete_time_entries_without_task_id(self):
        deletion_count = 0
        timeentry_ids = self.time_entry_repo.get_ids_without_task_id()
        for timeentry_id in timeentry_ids:
            self.time_entry_repo.set_int_where_id("marked_for_deletion", True, timeentry_id)
            deletion_count += 1
        return deletion_count

    def _set_missing_timezone(self, time_zone):
        return self.timebox_repo.set_missing_timezones(time_zone)

    def get_last_entry_with_ended_at_ms_or_last_pulse_ms(self, entries):
        latest_entry = None
        latest_timestamp = None
        for entry in entries:
            timestamp = entry.ended_at_ms
            if timestamp is None: timestamp = entry.last_pulse_ms
            if timestamp is None: continue
            if latest_timestamp is None or timestamp > latest_timestamp:
                latest_timestamp = timestamp
                latest_entry = entry
        return latest_entry

    def _delete_simply_bad(self, bad_begin, bad_end):
        repaired = 0
        for bad_id in range(bad_begin, bad_end + 1):
            self.time_entry_repo.set_int_where_id("marked_for_deletion", 1, bad_id)
            repaired += 1
        return repaired