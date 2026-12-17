from dataclasses import dataclass
from typing import ClassVar

from kworcs.infrastructure.database.repositories.TemporalRepo import TemporalRepo, TemporalDto


@dataclass
class DbSessionDto(TemporalDto):
    id: int
    session_id: int
    day_id: int
    week_id: int
    month_id: int
    quarter_id: int
    year_id: int

    @classmethod
    def from_row(cls, row) -> "DbSessionDto":
        return cls(
            id=cls._optional_int(row, "id"),
            session_id=cls._optional_int(row, "session_id"),
            started_at_ms=cls._required_int(row, "started_at_ms"),
            ended_at_ms=cls._optional_int(row, "ended_at_ms"),
            timezone_id=row["timezone_id"],
            day_id=cls._optional_int(row, "day_id"),
            week_id=cls._optional_int(row, "week_id"),
            month_id=cls._optional_int(row, "month_id"),
            quarter_id=cls._optional_int(row, "quarter_id"),
            year_id=cls._optional_int(row, "year_id"),
        )

@dataclass
class DayBoundedSessionRepo(TemporalRepo):
    table_name: ClassVar[str] = "db_sessions"

    def add_record(self, dbs : DbSessionDto):
        self.db_connection.cursor.execute(
            f"""
            INSERT INTO {self.table_name} (
                session_id, 
                started_at_ms, 
                ended_at_ms, 
                timezone_id,
                day_id, 
                week_id, 
                month_id, 
                quarter_id, 
                year_id
            ) 
            VALUES(?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                dbs.session_id,
                dbs.started_at_ms,
                dbs.ended_at_ms,
                dbs.timezone_id,
                dbs.day_id,
                dbs.week_id,
                dbs.month_id,
                dbs.quarter_id,
                dbs.year_id
            )
        )
        dbs.id = self.db_connection.cursor.lastrowid
        return dbs.id

    def get_dto_vector_where(self, where_field: str, value) -> list[DbSessionDto]:
        rows = self.get_row_vector_where(where_field, value)
        return [DbSessionDto.from_row(row) for row in rows]

    def get_dto_vector(self) -> list[DbSessionDto]:
        rows = self.get_row_vector()
        return [DbSessionDto.from_row(row) for row in rows]