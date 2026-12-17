from dataclasses import dataclass

from kworcs.domain.stateless_services.DocumentManagement.TaskTripleDocumentCreationAndAppendService import TaskTripleDocumentCreationAndAppendService

@dataclass(frozen=True)
class CreateTaskReferenceDocument:
    obsidian_document_creation_service : TaskTripleDocumentCreationAndAppendService

    def execute(self, domain_id : int | None = None, task_id : int | None = None):
        self.obsidian_document_creation_service.create_reference(domain_id, task_id)