from dataclasses import dataclass
from kworcs.domain.stateless_services.DocumentManagement.KnowledgebaseReferenceDocumentCreationService import KnowledgebaseReferenceDocumentCreationService


@dataclass(frozen=True)
class CreateTestKnowledgebaseReferenceDocument:
    kb_folder_reference_document_creation_service: KnowledgebaseReferenceDocumentCreationService

    def execute(self, knowledgebase_folder_id):
        self.kb_folder_reference_document_creation_service.execute(knowledgebase_folder_id)
        # TODO: publish event to update context panel document list