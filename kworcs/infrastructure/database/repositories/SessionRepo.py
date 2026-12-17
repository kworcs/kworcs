from dataclasses import dataclass
from typing import ClassVar

from kworcs.infrastructure.database.repositories.TemporalRepo import TemporalRepo, TemporalDto, PulsedTemporalDto


@dataclass
class SessionDto(PulsedTemporalDto):
    id: int

    @classmethod
    def from_row(cls, row) -> "SessionDto":
        return cls(
            id=cls._optional_int(row, "id"),
            started_at_ms=cls._required_int(row, "started_at_ms"),
            ended_at_ms=cls._optional_int(row, "ended_at_ms"),
            timezone_id=cls._optional_int(row, "timezone_id"),
            last_pulse_ms=cls._optional_int(row, "last_pulse_ms"),
        )

@dataclass
class SessionRepo(TemporalRepo):
    table_name: ClassVar[str] = "sessions"

    def add_record(self, s: SessionDto):
        self.db_connection.cursor.execute(
            f"""
            INSERT INTO {self.table_name} (
                started_at_ms,
                last_pulse_ms,
                ended_at_ms,
                timezone_id
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                s.started_at_ms,
                s.last_pulse_ms,
                s.ended_at_ms,
                s.timezone_id,
            )
        )
        s.id = self.db_connection.cursor.lastrowid
        return s.id

    def get_dto_vector_where(self, where_field: str, value) -> list[SessionDto]:
        rows = self.get_row_vector_where(where_field, value)
        return [SessionDto.from_row(row) for row in rows]

    def get_dto_vector(self) -> list[SessionDto]:
        rows = self.get_row_vector()
        return [SessionDto.from_row(row) for row in rows]

    def get_dto_vector_by_id(self, ids: list[int]) -> list[SessionDto]:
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

        return [SessionDto.from_row(row) for row in rows]

    def get_dto_vector_where_id_gt(self, checkpoint):
        ids_gt = self.get_vector_where_id_gt("id", checkpoint)
        return self.get_dto_vector_by_id(ids_gt)
