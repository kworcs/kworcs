from dataclasses import dataclass
from typing import ClassVar

from kworcs.infrastructure.database.repositories.Repository import Repository
from kworcs.infrastructure.database.validation_mixin.DtoMixin import DtoMixin


# CREATE TABLE KnowledgebaseDocumentOwnership (
#     document_id INTEGER PRIMARY KEY REFERENCES Document(id),
#     knowledgebase_folder_id INTEGER NOT NULL REFERENCES KnowledgebaseFolder(id)
# );

@dataclass
class KnowledgebaseDocumentOwnershipDto(DtoMixin):
    id: int
    knowledgebase_folder_id: int

    def __post_init__(self):
        self.validate_int_fields("id", "knowledgebase_folder_id")

    @classmethod
    def from_row(cls, row) -> "KnowledgebaseDocumentOwnershipDto":
        return cls(
            id=cls._optional_int(row, "id"),
            knowledgebase_folder_id=cls._required_int(row, "knowledgebase_folder_id")
        )

@dataclass
class KnowledgebaseDocumentOwnershipRepo(Repository):
    table_name: ClassVar[str] = "KnowledgebaseDocumentOwnership"

    def add_knowledgebase_document(self, document_id:int, knowledgebase_folder_id: int):
        self.db_connection.cursor.execute(
            f"INSERT INTO {self.table_name} (document_id, knowledgebase_folder_id) VALUES(?, ?)",
            (document_id, knowledgebase_folder_id)
        )
        return self.db_connection.cursor.lastrowid


    # -------------------------------------------------------------------------------------------------------------
    # Getters
    # -------------------------------------------------------------------------------------------------------------
    def get_knowledgebase_folder_id(self, document_id: int):
        return self.get_scalar_where(
            field_to_get="knowledgebase_folder_id",
            where_field="document_id",
            value=document_id
        )

    def get_folder_document_ids(self, folder_id: int):
        return self.get_vector_where(
            field_to_get="document_id",
            where_field="knowledgebase_folder_id",
            value=folder_id
        )

    # -------------------------------------------------------------------------------------------------------------
    # Setters
    # -------------------------------------------------------------------------------------------------------------
    def set_knowledgebase_folder_id(self, document_id: int, value : str):
        self.set_scalar_where_id("knowledgebase_folder_id", value, document_id)
