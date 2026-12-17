from dataclasses import dataclass
from typing import ClassVar

from kworcs.infrastructure.database.repositories.TemporalRepo import TemporalRepo, TemporalDto


@dataclass
class AbsenceDto(TemporalDto):
    id: int
    session_id: int
    last_pulse_ms: int

    @classmethod
    def from_row(cls, row) -> "SessionDto":
        return cls(
            id=cls._optional_int(row, "id"),
            session_id=cls._optional_int(row, "session_id"),
            started_at_ms=cls._required_int(row, "started_at_ms"),
            ended_at_ms=cls._optional_int(row, "ended_at_ms"),
            timezone_id=row["timezone_id"],
            last_pulse_ms=cls._optional_int(row, "last_pulse_ms"),
        )


@dataclass
class AbsenceRepo(TemporalRepo):
    table_name: ClassVar[str] = "absences"

    def add_record(self, w : AbsenceDto):
        self.db_connection.cursor.execute(
            f"""
            INSERT INTO {self.table_name} (
                session_id, 
                started_at_ms, 
                last_pulse_ms,
                ended_at_ms, 
                timezone_id
            ) 
            VALUES(?, ?, ?, ?, ?)
            """, (
                w.session_id,
                w.started_at_ms,
                w.last_pulse_ms,
                w.ended_at_ms,
                w.timezone_id
            )
        )
        w.id = self.db_connection.cursor.lastrowid
        return w.id

    def get_dto_vector(self) -> list[AbsenceDto]:
        rows = self.db_connection.cursor.execute(
            f"""
            SELECT *
            FROM {self.table_name}
            ORDER BY id
            """
        ).fetchall()

        return [AbsenceDto.from_row(row) for row in rows]

    def get_dto_vector_by_id(self, ids: list[int]) -> list[AbsenceDto]:
        if not ids:
            return []

        placeholders = ",".join("?" for _ in ids)

        rows = self.db_connection.cursor.execute(
            f"""
            SELECT *
            FROM {self.table_name}
            WHERE id IN ({placeholders})
            ORDER BY id
            """,
            ids
        ).fetchall()

        return [AbsenceDto.from_row(row) for row in rows]

    def get_by_session_id(self, session_id):
        ids = self.get_vector_where(
            field_to_get="id",
            where_field="session_id",
            value=session_id
        )
        return self.get_dto_vector_by_id(ids)

    def get_dto_vector_where(self, where_field: str, value) -> list[AbsenceDto]:
        rows = self.get_row_vector_where(where_field, value)
        return [AbsenceDto.from_row(row) for row in rows]

    def get_dto_vector(self) -> list[AbsenceDto]:
        rows = self.get_row_vector()
        return [AbsenceDto.from_row(row) for row in rows]