from dataclasses import dataclass

from kworcs.domain.stateless_services.DocumentManagement.TaskTripleDocumentCreationAndAppendService import TaskTripleDocumentCreationAndAppendService

@dataclass(frozen=True)
class CreateDocuments:
    obsidian_document_creation_service : TaskTripleDocumentCreationAndAppendService

    def execute(self, domain_id, task_id):
        self.obsidian_document_creation_service.execute(domain_id, task_id)