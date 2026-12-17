from dataclasses import dataclass
from typing import ClassVar

from kworcs.infrastructure.database.repositories.Repository import Repository
from kworcs.infrastructure.database.validation_mixin.DtoMixin import DtoMixin


# CREATE TABLE KnowledgebaseDocumentOwnership (
#     document_id INTEGER PRIMARY KEY REFERENCES Document(id),
#     task_id INTEGER NOT NULL REFERENCES KnowledgebaseFolder(id)
# );

@dataclass
class TaskDocumentOwnershipDto(DtoMixin):
    id: int
    task_id: int

    def __post_init__(self):
        self.validate_int_fields("id", "task_id")

    @classmethod
    def from_row(cls, row) -> "TaskDocumentOwnershipDto":
        return cls(
            id=cls._required_int(row, "id"),
            task_id=cls._required_int(row, "task_id")
        )

@dataclass
class TaskDocumentOwnershipRepo(Repository):
    table_name: ClassVar[str] = "TaskDocumentOwnership"

    def add_task_document(self, document_id:int, task_id: int):
        self.db_connection.cursor.execute(
            f"INSERT INTO {self.table_name} (document_id, task_id) VALUES(?, ?)",
            (document_id, task_id)
        )
        return self.db_connection.cursor.lastrowid


    # -------------------------------------------------------------------------------------------------------------
    # Getters
    # -------------------------------------------------------------------------------------------------------------
    def get_knowledgebase_folder_id(self, document_id: int):
        return self.get_scalar_where_id("task_id", document_id)

    # -------------------------------------------------------------------------------------------------------------
    # Setters
    # -------------------------------------------------------------------------------------------------------------
    def set_knowledgebase_folder_id(self, document_id: int, value : str):
        self.set_scalar_where_id("task_id", value, document_id)
