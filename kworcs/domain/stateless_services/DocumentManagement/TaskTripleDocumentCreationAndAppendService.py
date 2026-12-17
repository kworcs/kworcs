from dataclasses import dataclass

from kworcs.domain.stateless_services.DocumentManagement.MarkdownDocumentCreationAndAppendService import \
    MarkdownDocumentCreationAndAppendService
from kworcs.domain.stateless_services.Obsidian.VaultPathService import VaultPathService
from kworcs.domain.use_case_facades.AppQuery import AppQuery


@dataclass(frozen=True)
class TaskTripleDocumentCreationAndAppendService:
    vault_path_service : VaultPathService
    app_query: AppQuery
    markdown_document_creation_and_append_service: MarkdownDocumentCreationAndAppendService

    def execute(self, domain_id : int | None = None, task_id : int | None = None):
        if not domain_id:
            domain_id = self.app_query.get_selected_domain_id()

        if not task_id:
            task_id = self.app_query.get_selected_task()
        task_name = self.app_query.get_task_name(task_id)
        workbook_fspath = self.vault_path_service.task_workbook_fspath(domain_id, task_id)
        journal_fspath = self.vault_path_service.task_journal_fspath(domain_id, task_id)
        self.markdown_document_creation_and_append_service.create_or_append_workbook_file(
            workbook_fspath, task_name
        )
        self.markdown_document_creation_and_append_service.create_or_append_journal_file(
            journal_fspath, task_name
        )
        self.markdown_document_creation_and_append_service.create_reference_file(
            self.vault_path_service.task_reference_fspath(domain_id, task_id),
            task_name
        )
        return workbook_fspath

    def create_workbook(self, domain_id : int | None = None, task_id : int | None = None):
        if not domain_id:
            domain_id = self.app_query.get_selected_domain_id()

        if not task_id:
            task_id = self.app_query.get_selected_task()
        task_name = self.app_query.get_task_name(task_id)
        workbook_fspath = self.vault_path_service.task_workbook_fspath(domain_id, task_id)
        self.markdown_document_creation_and_append_service.create_or_append_workbook_file(
            workbook_fspath, task_name
        )
        return workbook_fspath

    def create_reference(self, domain_id : int | None = None, task_id : int | None = None):
        if not domain_id:
            domain_id = self.app_query.get_selected_domain_id()

        if not task_id:
            task_id = self.app_query.get_selected_task()
        task_name = self.app_query.get_task_name(task_id)
        reference_fspath = self.vault_path_service.task_reference_fspath(domain_id, task_id)
        self.markdown_document_creation_and_append_service.create_reference_file(
            reference_fspath,
            task_name
        )
        return reference_fspath

    def create_journal(self, domain_id : int | None = None, task_id : int | None = None):
        if not domain_id:
            domain_id = self.app_query.get_selected_domain_id()

        if not task_id:
            task_id = self.app_query.get_selected_task()
        task_name = self.app_query.get_task_name(task_id)
        journal_fspath = self.vault_path_service.task_journal_fspath(domain_id, task_id)
        self.markdown_document_creation_and_append_service.create_or_append_journal_file(
            journal_fspath, task_name
        )
        return journal_fspath
