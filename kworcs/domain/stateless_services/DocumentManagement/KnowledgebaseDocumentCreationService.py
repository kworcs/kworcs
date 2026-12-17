import re
from enum import Enum, auto
from pathlib import Path

from dataclasses import dataclass
from kworcs.domain.stateless_services.DocumentManagement.MarkdownDocumentCreationAndAppendService import MarkdownDocumentCreationAndAppendService
from kworcs.infrastructure.database.repositories.KnowledgebaseFolderRepo import KnowledgebaseFolderRepo

from kworcs.infrastructure.database.repositories.DocumentRepo import DocumentRepo
from kworcs.infrastructure.database.repositories.KnowledgebaseDocumentOwnershipRepo import KnowledgebaseDocumentOwnershipRepo

workbook_keywords = {"workbook", "journal", "diary", "log", "logbook"}

class DocumentType(Enum):
    REFERENCE = auto()
    WORKBOOK = auto()

    def get_document_type(filename) -> "DocumentType":
        filename = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", str(filename))
        words = set(re.findall(r"[a-zA-Z0-9]+", filename.casefold()))

        #if words & workbook_keywords:
        #    return DocumentType.WORKBOOK

        if any(keyword in filename.casefold() for keyword in workbook_keywords):
            return DocumentType.WORKBOOK

        return DocumentType.REFERENCE

@dataclass(frozen=True)
class KnowledgebaseDocumentCreationService:
    markdown_document_creation_and_append_service : MarkdownDocumentCreationAndAppendService
    knowledgebase_folder_repo : KnowledgebaseFolderRepo
    document_repo : DocumentRepo
    knowledge_document_ownership_repo: KnowledgebaseDocumentOwnershipRepo

    def execute(self, knowledgebase_folder_id: str, document_path: Path):
        if document_path.exists():
            return

        filename = document_path.name
        folder_name = self.knowledgebase_folder_repo.get_name_from_id(knowledgebase_folder_id)

        document_type = DocumentType.get_document_type(filename)

        if document_type == DocumentType.WORKBOOK:
            self.markdown_document_creation_and_append_service.create_or_append_workbook_file(document_path, folder_name)
        else:
            self.markdown_document_creation_and_append_service.create_reference_file(document_path, folder_name, is_knowledge_basedocument=True)

        # create a document record in the Documents Repo
        document_id = self.document_repo.add_document(filename)

        # create a document ownership record in the KnowledgeDocumentOwnership Repo
        self.knowledge_document_ownership_repo.add_knowledgebase_document(
            document_id, knowledgebase_folder_id
        )

    # def get_document_type(self, filename) -> DocumentType:
    #     filename = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", str(filename))
    #     words = set(re.findall(r"[a-zA-Z0-9]+", filename.casefold()))
    #
    #     if words & workbook_keywords:
    #         return DocumentType.WORKBOOK
    #
    #     return DocumentType.REFERENCE

