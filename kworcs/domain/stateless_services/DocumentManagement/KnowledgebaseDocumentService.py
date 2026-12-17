from dataclasses import dataclass
from typing import List

from kworcs.infrastructure.config.AppConfig import AppConfig
from kworcs.infrastructure.database.repositories.DocumentRepo import DocumentRepo, DocumentDto
from kworcs.infrastructure.database.repositories.KnowledgebaseDocumentOwnershipRepo import \
    KnowledgebaseDocumentOwnershipRepo


@dataclass(frozen=True)
class KnowledgebaseDocumentService:
    document_ownership_repo: KnowledgebaseDocumentOwnershipRepo
    docs_repo : DocumentRepo
    app_config : AppConfig

    def get_folder_document_dtos(self, kb_folder_id: int ) -> List[DocumentDto]:
        document_ids = self.document_ownership_repo.get_folder_document_ids(kb_folder_id)
        document_rows = self.docs_repo.get_row_vector_where_in(
            where_field="id",
            values=document_ids
        )
        document_dtos = DocumentDto.from_rows(document_rows)
        return document_dtos

    def get_recently_opened_documents(self) -> List[DocumentDto]:
        return self.docs_repo.get_recently_opened_documents(
            self.app_config.number_of_recently_used_items
        )
