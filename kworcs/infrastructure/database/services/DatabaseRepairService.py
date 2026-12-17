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
class DatabaseRepairService:
    timebox_manager: TimeboxManager
    timebox_repo: TimeboxRepo
    time_entry_repo: TimeEntryRepo
    reset_tn : ResetTemporalNormalisationPeriodsAndMetrics
    app_config : AppConfig

    def __post_init__(self):
        self.logger = logging.getLogger(__name__)
        self.active_timebox_id = self.timebox_manager.get_timebox_id()
        self.active_time_entry_id = self.timebox_manager.get_time_entry_id()

    def execute(self) -> None:
        """
        Repairs incomplete records left behind after an unexpected shutdown.

        Repair order:

        1. Repair inactive TimeEntries.
        2. Repair inactive Timeboxes.
        3. Remove unrecoverable inactive records.
        """

        self.logger.info("Running database repair...")

        repaired_entry_count, entry_deletion_count = self._repair_time_entries()
        repaired_timebox_count, timebox_deletion_count = self._repair_timeboxes()
        if repaired_entry_count > 0 or repaired_timebox_count > 0: self.reset_tn.execute()

        self.logger.info(
            "Database repair complete. "
            "----------------------------"
            "Repaired %d time entries, "
            "Marked %d time entries for deletion, "
            "Repaired %d timeboxes, "
            "Marked %d timeboxes for deletion, ",
            repaired_entry_count, entry_deletion_count, repaired_timebox_count, timebox_deletion_count,
        )

    # ------------------------------------------------------------------

    def _repair_time_entries(self) -> tuple[int, int]:
        repaired_count = 0
        deletion_count = 0
        time_entry_dicts = self.time_entry_repo.get_inactive_open_records(self.active_time_entry_id)
        for time_entry_dict in time_entry_dicts:
            # only last_pulse_ms: fix
            ended_at_ms = time_entry_dict["ended_at_ms"]
            last_pulse_ms = time_entry_dict["last_pulse_ms"]
            time_entry_id = time_entry_dict["id"]
            if ended_at_ms is None and last_pulse_ms is not None:
                ended_at_ms = last_pulse_ms
                self.time_entry_repo.set_int_where_id("ended_at_ms", ended_at_ms, time_entry_id)
                repaired_count += 1
            # both None: delete
            elif ended_at_ms is None and last_pulse_ms is None:
                self.time_entry_repo.set_int_where_id("marked_for_deletion", True, time_entry_id)
                deletion_count += 1
                continue
            else:
                self.logger.info("unhandled case, ended_at_ms: {ended_at_ms} last_pulse_ms: {last_pulse_ms}")
        return repaired_count, deletion_count

    # ------------------------------------------------------------------

    def _repair_timeboxes(self) -> tuple[int, int]:
        repaired = 0
        deletion_count = 0
        timebox_dicts = self.timebox_repo.get_inactive_open_records(self.active_timebox_id)
        for timebox_dict in timebox_dicts:
            ended_at_ms = timebox_dict["ended_at_ms"]
            last_pulse_ms = timebox_dict["last_pulse_ms"]
            timebox_id = timebox_dict["id"]
            # only has last_pulse_ms: fix
            if ended_at_ms is None and last_pulse_ms is not None:
                ended_at_ms = last_pulse_ms
                last_pulse_ms = None
                self.timebox_repo.set_int_where_id("ended_at_ms", ended_at_ms, timebox_id)
                self.timebox_repo.set_scalar_where_id("last_pulse_ms", None, timebox_id)
                repaired += 1
            # both None: check for time_entries
            elif ended_at_ms is None and last_pulse_ms is None:
                entries = self.time_entry_repo.get_by_timebox_id(timebox_id)
                # get the last entry which has ended_at_ms or last_pulse_ms set
                entry = self._get_last_entry_with_ended_at_ms_or_last_pulse_ms(entries)
                if entry:
                    if entry.ended_at_ms:
                        self.timebox_repo.set_int_where_id("ended_at_ms", entry.ended_at_ms, timebox_id)
                    elif entry.last_pulse_ms:
                        self.timebox_repo.set_int_where_id("ended_at_ms", entry.last_pulse_ms, timebox_id)
                    repaired += 1
                else:
                    self.timebox_repo.set_int_where_id("marked_for_deletion", True, timebox_id)
                    deletion_count += 1
                continue
            else:
                self.logger.info(
                    "Unhandled case: ended_at_ms=%s last_pulse_ms=%s",
                    ended_at_ms,
                    last_pulse_ms,
                )
        return repaired, deletion_count

    def _get_last_entry_with_ended_at_ms_or_last_pulse_ms(self, entries):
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
