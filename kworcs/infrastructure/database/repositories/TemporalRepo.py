import logging
import threading
from dataclasses import dataclass
from typing import ClassVar, Tuple

from kworcs.domain.Util.ZonedTime import ZonedTime
from kworcs.domain.entities.Clock import Clock
from kworcs.infrastructure.database.repositories.Repository import Repository
from kworcs.infrastructure.database.validation_mixin.DtoMixin import DtoMixin
from kworcs.ui.ReportsTab.TimePeriod import TimePeriod


@dataclass
class TemporalDto(DtoMixin):
    started_at_ms: int
    ended_at_ms: int
    timezone_id: int

    @classmethod
    def from_row(cls, row) -> "TemporalDto":
        return cls(
            started_at_ms=cls._required_int(row, "started_at_ms"),
            ended_at_ms=cls._optional_int(row, "ended_at_ms"),
            timezone_id=cls._optional_int(row, "timezone_id"),
        )

    def to_time_period(self) -> TimePeriod:
        return TimePeriod(
            self.started_at_ms,
            self.ended_at_ms,
        )

@dataclass
class PulsedTemporalDto(TemporalDto):
    last_pulse_ms: int

@dataclass
class RepairDto(DtoMixin):
    id: int
    ended_at_ms: int
    last_pulse_ms: int

    @classmethod
    def from_row(cls, row) -> "RepairDto":
        return cls(
            id=cls._required_int(row, "id"),
            ended_at_ms=cls._optional_int(row, "ended_at_ms"),
            last_pulse_ms=cls._optional_int(row, "last_pulse_ms"),
        )

@dataclass
class TemporalRepo(Repository):
    clock : Clock
    table_name: ClassVar[str]

    def __post_init__(self):
        object.__setattr__(self, "_lock", threading.Lock())
        self.logger = logging.getLogger(__name__)

    def do_start(self, time_zone, started_at_ms: int = None) -> Tuple[int, int]:
        started_at_ms = started_at_ms or ZonedTime(self.clock.now()).epoch_ms
        with self._lock:
            cur = self.db_connection.connection.execute(
                f"INSERT INTO {self.table_name} (started_at_ms, timezone_id) VALUES (?, ?)",
                (started_at_ms, time_zone)
            )
            return cur.lastrowid
            #return (cur.lastrowid, started_at_ms)

    def do_stop(self, entry_id: int, ended_at_ms= None):

        ended_at_ms = ended_at_ms or ZonedTime(self.clock.now()).epoch_ms

        self.set_scalar_where_id("ended_at_ms", ended_at_ms, entry_id)
        self.set_scalar_where_id("last_pulse_ms", None, entry_id)
        self.db_connection.connection.commit()

        # self.db_connection.connection.execute(
        #     f"UPDATE {self.table_name} SET ended_at_ms=? WHERE id=?",
        #     (ended_at_ms, time_entry_id)
        # )

        return entry_id #, ended_at_ms

    def get_started_at(self, time_entry_id):
        return self.get_epoch_ms_where_id("started_at_ms", time_entry_id)

    def get_ended_at(self, record_id):
        return self.get_epoch_ms_where_id("ended_at_ms", record_id)

    def set_ended_at(self, record_id):
        self.set_scalar_where_id("ended_at_ms", record_id)

    def update_duration(self, id : int, duration_ms : int):
        self.db_connection.connection.execute(
            f"UPDATE {self.table_name} SET duration_ms=? WHERE id=?",
            (duration_ms, id)
        )

    def set_last_pulse(self, time_entry_id: int = None, last_pulse_ms: int = None):
        if last_pulse_ms is None:
            last_pulse_ms = ZonedTime(self.clock.now()).epoch_ms
        # if time_entry_id is None:
        #     self.get

        self.set_int_where_id("last_pulse_ms", last_pulse_ms, time_entry_id)

    def get_last_pulse(self, time_entry_id: int):
        return self.get_int_where_id("last_pulse_ms", time_entry_id)

    def get_earliest_started_at(self, checkpoint=None):
        # row = self.db_connection.connection.execute(
        #     f"SELECT MIN(started_at_ms) AS first_started_at FROM {self.table_name};"
        # ).fetchone()
        row = self.db_connection.connection.execute(
            f"SELECT MIN(started_at_ms) AS first_started_at FROM {self.table_name} WHERE ID > (?);", (checkpoint,)
        ).fetchone()
        result = row["first_started_at"]
        return result

    def get_earliest_started_at_timebox_on_logical_day(self, day_id):
        row = self.db_connection.connection.execute(
            f"SELECT MIN(max_at_ms) AS first_started_at FROM day_bounded_timeboxes WHERE day_id = (?);", (day_id,)
        ).fetchone()
        result = row["first_started_at"]
        return result

    def get_latest_ended_at_timebox_on_logical_day(self, day_id):
        row = self.db_connection.connection.execute(
            f"SELECT MAX(max_at_ms) AS last_ended_at FROM day_bounded_timeboxes WHERE day_id = (?);", (day_id,)
        ).fetchone()
        result = row["last_ended_at"]
        return result

    def get_latest_date(self):
        row = self.db_connection.connection.execute(
            f"""
            SELECT MAX(
                MAX(started_at_ms),
                MAX(ended_at_ms)
            ) AS latest_ms
            FROM {self.table_name};
            """
        ).fetchone()

        return row["latest_ms"]

    def get_max_started_at(self):
        row = self.db_connection.connection.execute(
            f"SELECT MAX(started_at_ms) AS max_started_at FROM {self.table_name};"
        ).fetchone()
        result = row["max_started_at"]
        return result

    def get_record_started_at(self, timebox_id):
        if timebox_id is None:
            raise RuntimeError("Timebox ID required")
        return self.get_epoch_ms_where_id("started_at_ms", timebox_id)

    def get_record_ended_at(self, timebox_id):
        if timebox_id is None:
            raise RuntimeError("Timebox ID required")
        return self.get_epoch_ms_where_id("ended_at_ms", timebox_id)

    def repair_all_temporal_records(self) -> bool:
        changed = False
        for repair_dto in [
            RepairDto.from_row(r)
            for r in self.execute(
                f"""
                SELECT id, ended_at_ms, last_pulse_ms 
                FROM {self.table_name} 
                WHERE ended_at_ms IS NULL and last_pulse_ms IS NOT NULL
                """
            ).fetchall()
        ]:
            assert repair_dto.ended_at_ms is None
            assert repair_dto.last_pulse_ms is not None
            assert repair_dto.id is not None
            self.do_stop(repair_dto.id, repair_dto.last_pulse_ms)
            changed = True
            self.logger.info(f"repaired id {repair_dto.id} on table {self.table_name}")
        return changed

    def get_temporal_dto_vector(self) -> list[TemporalDto]:
        rows = self.db_connection.cursor.execute(
            f"""
            SELECT started_at_ms, ended_at_ms, timezone_id
            FROM {self.table_name}
            ORDER BY id
            """
        ).fetchall()
        return [TemporalDto.from_row(row) for row in rows]

    def get_temporal_dto_vector_where(self, where_field: str, value):
        if where_field is None: raise RuntimeError("where_field cannot be None")
        if value is None: raise RuntimeError("value cannot be None")
        rows = self.db_connection.cursor.execute(
            f"SELECT started_at_ms, ended_at_ms, timezone_id FROM {self.table_name} WHERE {where_field} = ?",
            (value,)
        ).fetchall()
        return [TemporalDto.from_row(row) for row in rows]

    def set_timezone_id_on_all_records(self, new_timezone_id:int):
        for record_id in self.get_all_field_values(field_to_get="id"):
            self.set_scalar_where_id(
                field_name="timezone_id",
                value=new_timezone_id,
                id=record_id
            )