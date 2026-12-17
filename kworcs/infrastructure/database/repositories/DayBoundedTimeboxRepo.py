from typing import List, ClassVar

from kworcs.infrastructure.database.dto.DayBoundedTimeboxDto import DayBoundedTimeboxDto
from kworcs.infrastructure.database.repositories.TimeboxRepo import TimeboxRepo

from dataclasses import dataclass
from kworcs.domain.entities.Clock import Clock
from kworcs.infrastructure.database.DbConnection import DbConnection


@dataclass#(frozen=True)
class DayBoundedTimeboxRepo(TimeboxRepo):
    db_connection: DbConnection
    clock: Clock
    table_name: ClassVar[str] = "day_bounded_timeboxes"

    def add_record(self, dbtb : DayBoundedTimeboxDto) -> int:
        cursor = self.db_connection.connection.execute(
            f"""
            INSERT INTO {self.table_name} (
                orig_timebox_id, 
                task_id, 
                started_at_ms, 
                ended_at_ms,
                timezone_id, 
                absence_ms, 
                duration_ms, 
                day_id, 
                week_id, 
                month_id, 
                quarter_id, 
                year_id
            ) 
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                dbtb.orig_timebox_id, dbtb.task_id,
                dbtb.started_at_ms, dbtb.ended_at_ms,
                dbtb.timezone_id,
                dbtb.absence_ms, dbtb.duration_ms,
                dbtb.day_id,
                dbtb.week_id,
                dbtb.month_id,
                dbtb.quarter_id,
                dbtb.year_id
                )
            )
        dbtb.id = cursor.lastrowid
        return cursor.lastrowid

    def append(self, day_bound_timeboxes : List[DayBoundedTimeboxDto]):
        for day_bound_timebox in day_bound_timeboxes:
            self.add_record(day_bound_timebox)

    def save_durations(self, dbtb : DayBoundedTimeboxDto):
        cur = self.db_connection.connection.execute(
            f"UPDATE {self.table_name} SET duration_ms=?, absence_ms=? WHERE id=?",
            (dbtb.duration_ms, dbtb.absence_ms, dbtb.id)
        )

    def get_dbtb_duration_ms(self, dbtb_id):
        return self.get_int_where_id("duration_ms", dbtb_id)

    def get_dbtb_absence_ms(self, dbtb_id):
        return self.get_int_where_id("absence_ms", dbtb_id)

    def list_all_timeboxes_not_yet_metrics_processed(self, checkpoint) -> List[DayBoundedTimeboxDto]:
        rows = self.db_connection.connection.execute(
            f"SELECT * FROM {self.table_name} WHERE id > ?", (checkpoint,)
        ).fetchall()
        return [DayBoundedTimeboxDto.from_row(r) for r in rows]

    def list_all_metrics_processed(self) -> List[DayBoundedTimeboxDto]:
        rows = self.db_connection.connection.execute(
            f"SELECT * FROM {self.table_name} WHERE metrics_processed = 1"
        ).fetchall()
        return [DayBoundedTimeboxDto.from_row(r) for r in rows]

    def get_metrics_unprocessed_count(self) -> int:
        dtos = self.list_all_timeboxes_not_yet_metrics_processed()
        return len(dtos)

    def list_all_started_at(self):
        rows = self.db_connection.connection.execute(
            f"SELECT started_at_ms FROM {self.table_name}"
        ).fetchall()
        return [int(r["started_at_ms"]) for r in rows]

    def list_all(self) -> List[DayBoundedTimeboxDto]:
        rows = self.db_connection.connection.execute(
            f"SELECT * FROM {self.table_name}"
        ).fetchall()
        return [DayBoundedTimeboxDto.from_row(r) for r in rows]

    def get_by_id(self, timebox_id) -> DayBoundedTimeboxDto:
        row = self.db_connection.connection.execute(
            f"SELECT * FROM {self.table_name} WHERE id=?", (timebox_id,)
        ).fetchone()
        return DayBoundedTimeboxDto.from_row(row)

    def get_day_ids(self):
        pass

    def delete_all(self) -> None:
        self.db_connection.cursor.execute("DELETE FROM day_bounded_timeboxes")

    def get_dto_vector(self) -> list[DayBoundedTimeboxDto]:
        rows = self.get_row_vector()
        return [DayBoundedTimeboxDto.from_row(row) for row in rows]