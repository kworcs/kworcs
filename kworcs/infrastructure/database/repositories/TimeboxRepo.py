import logging
from typing import List, ClassVar
import threading
from dataclasses import dataclass

from kworcs.domain.Util.ZonedTime import ZonedTime
from kworcs.infrastructure.database.dto.RecentItemDto import RecentItemDto
from kworcs.infrastructure.database.dto.TimeboxDto import TimeboxDto
from kworcs.domain.entities.Clock import Clock
from kworcs.infrastructure.database.DbConnection import DbConnection
from kworcs.infrastructure.database.repositories.TemporalRepo import TemporalRepo


@dataclass#(frozen=True)
class TimeboxRepo(TemporalRepo):
    db_connection: DbConnection
    clock: Clock
    table_name: ClassVar[str] = "timeboxes"

    def __post_init__(self):
        self.logger = logging.getLogger(__name__)
        object.__setattr__(self, "_lock", threading.Lock())

    def _from_row(self, row):
        return TimeboxDto.from_row(row)

    def get_node_types(self):
        rows = self.db_connection.connection.execute(f"""
            SELECT
                t.node_type
            FROM (
                SELECT
                    node_type
                FROM timeboxes
                GROUP BY node_type
                ORDER BY node_type DESC
            ) 
            ;"""
        ).fetchall()
        return [r["node_type"] for r in rows]

    def get_recent_items(self, number_of_items):
        rows = self.db_connection.connection.execute(f"""
            SELECT
                r.task_id,
                t.name,
                t.projection_id
            FROM (
                SELECT
                    task_id,
                    MAX(started_at_ms) AS last_used
                FROM timeboxes
                GROUP BY task_id
            ) AS r
            JOIN tasks t
                ON t.id = r.task_id
                AND t.completed_at_ms IS NULL
            ORDER BY
                r.last_used DESC
            LIMIT ?;""", (number_of_items, )).fetchall()
        entries = []
        return [RecentItemDto.from_row(r) for r in rows]

    def create_timebox(self, task_id: int, timezone_id : int, started_at_ms: int = None):
        tb_id = self.do_start(started_at_ms) # , started_at_ms
        self.set_scalar_where_id("task_id", task_id, tb_id)
        self.set_scalar_where_id("timezone_id", timezone_id, tb_id)
        return tb_id #, started_at_ms

        # started_at_ms = started_at_ms or ZonedTime(self.clock.now()).epoch_ms
        # with self._lock:
        #     cur = self.db_connection.connection.execute(
        #         f"INSERT INTO {self.table_name} (task_id, started_at_ms, time_zone) VALUES (?, ?, ?)",
        #         (task_id, started_at_ms, time_zone)
        #     )
        #
        #     lastrowid = cur.lastrowid
        #     return lastrowid

    def end_timebox(self, timebox_id: int, ended_at_ms: int = None):
        timebox_id = self.do_stop(timebox_id, ended_at_ms)

        # if ended_at_ms is None: ended_at_ms = ended_at_ms or ZonedTime(self.clock.now()).epoch_ms
        # self.set_int_where_id("ended_at_ms", ended_at_ms, timebox_id)
        # self.set_scalar_where_id("last_pulse_ms", None, timebox_id)


    def get_timebox_task_id(self, timebox_id):
        if timebox_id is None:
            raise RuntimeError("Timebox ID required")
        return self.get_int_where_id("task_id", timebox_id)

    def list_all(self) -> List[TimeboxDto]:
        rows = self.db_connection.connection.execute(
            f"SELECT * FROM {self.table_name}"
        ).fetchall()
        return [TimeboxDto.from_row(r) for r in rows]

    def list_all_TemporalNormalisation_unprocessed(self, checkpoint : int) -> List[TimeboxDto]:
        rows = self.db_connection.connection.execute(
            f"""SELECT * FROM {self.table_name} WHERE id > ? """, (checkpoint,)
        ).fetchall()
        return [TimeboxDto.from_row(r) for r in rows]

    def list_all_TemporalNormalisation_processed(self, checkpoint : int) -> List[TimeboxDto]:
        rows = self.db_connection.connection.execute(
             f"""SELECT * FROM {self.table_name} WHERE id <= ? """, (checkpoint,)
        ).fetchall()
        return [TimeboxDto.from_row(r) for r in rows]

    def get_TemporalNormalisation_unprocessed_count(self, checkpoint: int) -> int:
        row = self.db_connection.connection.execute(
            f"""SELECT COUNT(*) FROM {self.table_name} WHERE id > ?""", (checkpoint,)
        ).fetchone()
        return row[0]

    def get_TemporalNormalisation_processed_count(self, checkpoint: int) -> int:
        row = self.db_connection.connection.execute(
            f"""SELECT COUNT(*) FROM {self.table_name} WHERE id <= ?""", (checkpoint,)
        ).fetchone()
        return row[0]

    def get_by_id(self, timebox_id) -> TimeboxDto:
        row = self.db_connection.connection.execute(
            f"SELECT * FROM {self.table_name} WHERE id=?", (timebox_id,)
        ).fetchone()
        return TimeboxDto.from_row(row)

    def mark_for_deletion(self, time_entry_id: int):
        self.set_int_where_id("mark_for_deletion", 1, time_entry_id)

    def unmark_for_deletion(self, time_entry_id: int):
        self.set_int_where_id("mark_for_deletion", 0, time_entry_id)

    def set_missing_timezones(self, timezone_id):
        repaired = 0
        for missing_timezone_id in self.get_missing_field_ids("timezone_id"):
            self.set_scalar_where_id("timezone_id", timezone_id, missing_timezone_id)
            repaired += 1
        return repaired

    def get_dto_vector(self) -> list[TimeboxDto]:
        rows = self.get_row_vector()
        return [TimeboxDto.from_row(row) for row in rows]



