from dataclasses import dataclass
from typing import ClassVar

from kworcs.domain.Util.ZonedTime import ZonedTime
from kworcs.domain.entities.Clock import Clock
from kworcs.infrastructure.database.repositories.Repository import Repository
from kworcs.infrastructure.database.validation_mixin.DtoMixin import DtoMixin


# CREATE TABLE IF NOT EXISTS Documents (
#     id INTEGER PRIMARY KEY,
#     filename TEXT,
#     document_type TEXT,
#     document_format TEXT,
#     created_at_ms INTEGER,
#     last_opened_at_ms INTEGER,
#     auto_launch INTEGER
# );

@dataclass
class DocumentDto(DtoMixin):
    id: int
    filename: str
    document_type: str
    document_format: str
    created_at_ms: int
    last_opened_at_ms: int | None = None
    auto_launch: bool = False

    def __post_init__(self):
        self.validate_int_fields("id", "created_at_ms", "last_opened_at_ms")

    @classmethod
    def from_row(cls, row) -> "DocumentDto":
        return cls(
            id=cls._optional_int(row, "id"),
            filename=cls._required_str(row, "filename"),
            document_type=cls._optional_str(row, "document_type"),
            document_format=cls._optional_str(row, "document_format"),
            created_at_ms=cls._optional_int(row, "created_at_ms"),
            last_opened_at_ms=cls._optional_int(row, "last_opened_at_ms"),
            auto_launch=cls._optional_int(row, "auto_launch"),
        )

    @classmethod
    def from_rows(cls, rows) -> list["DocumentDto"]:
        return [cls.from_row(row) for row in rows]


@dataclass
class DocumentRepo(Repository):
    table_name: ClassVar[str] = "Documents"
    clock: Clock

    def add_document(self, filename: str):
        created_at_ms = ZonedTime(self.clock.now()).epoch_ms
        self.db_connection.cursor.execute(
            f"INSERT INTO {self.table_name} (filename, created_at_ms) VALUES(?, ?)",
            (filename, created_at_ms)
        )
        return self.db_connection.cursor.lastrowid

    # -------------------------------------------------------------------------------------------------------------
    # Getters
    # -------------------------------------------------------------------------------------------------------------
    def get_document_type(self, document_id: int):
        return self.get_scalar_where_id("document_type", document_id)

    def get_document_format(self, document_id: int):
        return self.get_scalar_where_id("document_format", document_id)

    def get_auto_launch(self, document_id: int):
        return self.get_scalar_where_id("auto_launch", document_id)

    def get_last_opened_at_ms(self, document_id: int):
        return self.get_scalar_where_id("last_opened_at_ms", document_id)

    def get_dto_by_id(self, document_id) -> DocumentDto:
        row = self.db_connection.connection.execute(
            f"SELECT * FROM {self.table_name} WHERE id=?", (document_id,)
        ).fetchone()
        return DocumentDto.from_row(row)

    # -------------------------------------------------------------------------------------------------------------
    # Setters
    # -------------------------------------------------------------------------------------------------------------
    def set_document_type(self, document_id: int, value : str):
        self.set_scalar_where_id("document_type", value, document_id)

    def set_document_format(self, document_id: int, value : str):
        self.set_scalar_where_id("document_format", value, document_id)

    def set_auto_launch(self, document_id: int, value : str):
        self.set_scalar_where_id("auto_launch", value, document_id)

    def set_last_opened_at_ms(
            self,
            document_id,
            now_ms=ZonedTime().epoch_ms
    ):
        if document_id is None:
            return
        self.set_int_where_id("last_opened_at_ms", now_ms, document_id)

    # Functions

    # def get_recent_items(self, number_of_items):
    #     rows = self.db_connection.connection.execute(f"""
    #         SELECT
    #             r.task_id,
    #             t.name,
    #             t.projection_id
    #         FROM (
    #             SELECT
    #                 task_id,
    #                 MAX(started_at_ms) AS last_used
    #             FROM timeboxes
    #             GROUP BY task_id
    #         ) AS r
    #         JOIN tasks t
    #             ON t.id = r.task_id
    #             AND t.completed_at_ms IS NULL
    #         ORDER BY
    #             r.last_used DESC
    #         LIMIT ?;""", (number_of_items, )).fetchall()
    #     entries = []
    #     return [RecentItemDto.from_row(r) for r in rows]

    
    # CREATE TABLE IF NOT EXISTS Documents (
    #     id INTEGER PRIMARY KEY,
    #     filename TEXT,
    #     document_type TEXT,
    #     document_format TEXT,
    #     created_at_ms INTEGER,
    #     last_opened_at_ms INTEGER,
    #     auto_launch INTEGER
    # );

    def get_recently_opened_documents(self, number_of_items: int):
        rows = self.db_connection.connection.execute(
            f"""
            SELECT *
            FROM {self.table_name}
            WHERE last_opened_at_ms IS NOT NULL
            ORDER BY last_opened_at_ms DESC
            LIMIT ?;
            """,
            (number_of_items,),
        ).fetchall()

        return [DocumentDto.from_row(row) for row in rows]

    def get_filename(self, document_id):
        return self.get_scalar_where_id("filename", document_id)