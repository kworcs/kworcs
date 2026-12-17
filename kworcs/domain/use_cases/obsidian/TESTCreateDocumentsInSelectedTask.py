from dataclasses import dataclass

from kworcs.domain.stateless_services.DocumentManagement.TaskTripleDocumentCreationAndAppendService import TaskTripleDocumentCreationAndAppendService
from kworcs.domain.use_case_facades.AppQuery import AppQuery


@dataclass(frozen=True)
class TESTCreateDocumentsInSelectedTask:
    obsidian_document_creation_service : TaskTripleDocumentCreationAndAppendService
    app_query : AppQuery

    def execute(self):
        domain_id = self.app_query.get_selected_domain_id()
        task_id = self.app_query.get_selected_task(domain_id)

        self.obsidian_document_creation_service.execute(domain_id, task_id)