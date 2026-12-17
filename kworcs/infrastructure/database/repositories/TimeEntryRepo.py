from typing import List, Optional, ClassVar, Tuple

from kworcs.infrastructure.database.dto.TimeEntryDto import TimeEntryDto
from dataclasses import dataclass
from kworcs.infrastructure.database.repositories.TemporalRepo import TemporalRepo


@dataclass#(frozen=True)
class TimeEntryRepo(TemporalRepo):
    table_name: ClassVar[str] = "time_entries"

    def _from_row(self, row):
        return TimeEntryDto.from_row(row)

    def start(self, task_id: int, timebox_id : int, started_at_ms: int = None) -> Tuple[int, int]:
        te_id = self.do_start(started_at_ms)
        self.set_scalar_where_id("timebox_id", timebox_id, te_id)
        self.set_scalar_where_id("task_id", task_id, te_id)
        started_at_ms = self.get_scalar_where_id("started_at_ms", te_id)
        return te_id, started_at_ms

    def stop(self, time_entry_id: int, ended_at_ms= None):

        time_entry_id = self.do_stop(time_entry_id, ended_at_ms)

        started_at_ms = self.get_started_at(time_entry_id)
        ended_at_ms = self.get_ended_at(time_entry_id)

        # row = self.db_connection.connection.execute(
        #     f"SELECT started_at_ms FROM {self.table_name} WHERE id=? AND ended_at_ms IS NULL", (time_entry_id,)
        # ).fetchone()
        # if not row:
        #     raise ValidationError("TimeEntry does not exist or already stopped")
        # raw_started_at = row["started_at_ms"]
        # started_at_ms = int(raw_started_at)

        duration_seconds = (ended_at_ms - started_at_ms) / 1000
        self.set_scalar_where_id("duration_seconds", duration_seconds, time_entry_id)

        # self.db_connection.connection.execute(
        #     f"UPDATE {self.table_name} SET ended_at_ms=?, duration_seconds=? WHERE id=?",
        #     (ended_at_ms, duration_seconds, time_entry_id)
        # )

        return duration_seconds, ended_at_ms

    def list_all(self) -> List[TimeEntryDto]:
        rows = self.db_connection.connection.execute(
            f"SELECT * FROM {self.table_name}"
        ).fetchall()
        entries = []
        for r in rows:
            entries.append(TimeEntryDto.from_row(r))
        return entries if rows else None

    def create_timebox(self, task_id):
        return self.start(task_id)

    def get_time_entry_ids_and_durations_dict(self, timebox_id):
        rows = self.db_connection.connection.execute(
            f"SELECT * FROM {self.table_name} WHERE timebox_id=?", (timebox_id,)
        ).fetchall()
        cache_values = {}
        for r in rows:
            id = r["id"]
            duration_seconds = r["duration_seconds"]
            cache_values[id] = duration_seconds
        return cache_values

    def get_task_time_elapsed_seconds(self, task_id):
        rows = self.db_connection.connection.execute(
            f"SELECT duration_seconds FROM {self.table_name} WHERE task_id=?", (task_id,)
        ).fetchall()
        total_duration_seconds = 0
        for r in rows:
            duration_seconds = r["duration_seconds"]
            if duration_seconds is not None:
                total_duration_seconds += int(duration_seconds)
        return total_duration_seconds

    def get_by_timebox_id(self, timebox_id) -> List[TimeEntryDto]:
        rows = self.db_connection.connection.execute(
            f"SELECT * FROM {self.table_name} WHERE timebox_id=? and marked_for_deletion = 0", (timebox_id,)
        ).fetchall()
        return [
            TimeEntryDto.from_row(row)
            for row in rows
        ]

    def get_by_id(self, time_entry_id) -> TimeEntryDto:
        row = self.db_connection.connection.execute(
            f"SELECT * FROM {self.table_name} WHERE id=?", (time_entry_id,)
        ).fetchone()
        return TimeEntryDto.from_row(row)

    def get_open_entry(self) -> Optional[TimeEntryDto]:
        row = self.db_connection.connection.execute(
            f"SELECT * FROM {self.table_name} WHERE ended_at_ms IS NULL"
        ).fetchone()
        return TimeEntryDto.from_row(row) if row else None


    def mark_for_deletion(self, time_entry_id: int):
        self.set_int_where_id("mark_for_deletion", 1, time_entry_id)

    def unmark_for_deletion(self, time_entry_id: int):
        self.set_int_where_id("mark_for_deletion", 0, time_entry_id)

    def get_dto_vector(self) -> list[TimeEntryDto]:
        rows = self.get_row_vector()
        return [TimeEntryDto.from_row(row) for row in rows]
