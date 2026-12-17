from dataclasses import dataclass
from pathlib import Path

from kworcs.application.ApplicationServices.UnarchiveTaskDocumentsApplicationService import \
    UnarchiveTaskDocumentsApplicationService
from kworcs.application.Events.publishers.TaskHierarchyChangedPublisher import TaskHierarchyChangedPublisher
from kworcs.application.Events.publishers.TaskSelectionChangedPublisher import TaskSelectionChangedPublisher
from kworcs.domain.stateful_services.SelectionManager import SelectionManager
from kworcs.domain.stateless_services.Obsidian.VaultPathService import VaultPathService
from kworcs.domain.stateless_services.DocumentManagement.VaultFilesystemService import VaultFilesystemService
from kworcs.domain.stateless_services.DocumentManagement.WikiLinkArchiveUpdateService import WikiLinkArchiveUpdateService
from kworcs.domain.use_case_facades.AppQuery import AppQuery
from kworcs.infrastructure.database.repositories.AppStateRepo import AppStateRepo
from kworcs.infrastructure.database.repositories.TaskRepo import TaskRepo


@dataclass(frozen=True)
class UncompleteTask:
    task_repo: TaskRepo
    task_hierarchy_changed_publisher: TaskHierarchyChangedPublisher
    task_selection_changed_publisher: TaskSelectionChangedPublisher
    task_selection_manager : SelectionManager
    unarchive_task_documents : UnarchiveTaskDocumentsApplicationService
    app_query : AppQuery
    vault_path_service: VaultPathService
    link_integrity_service: WikiLinkArchiveUpdateService
    app_state_repo : AppStateRepo
    obsidian_vault_filesystem_service : VaultFilesystemService

    def execute(self, task_id):
        selected_domain = self.app_state_repo.get_selected_domain_id()
        orig_document_dir = self.vault_path_service.task_fspath(selected_domain, task_id)
        self.task_repo.uncomplete_task(task_id)
        new_document_dir = self.vault_path_service.task_fspath(selected_domain, task_id)
        self.obsidian_vault_filesystem_service.move(orig_document_dir, new_document_dir)

        vault_root_dir = self.vault_path_service.vault_fspath()
        orig_document_dir_relative = Path(orig_document_dir).relative_to(vault_root_dir)
        completed_document_dir_relative = Path(new_document_dir).relative_to(vault_root_dir)

        #self.link_integrity_service.reverse_update_links(task_path=domain_and_task_path)
        self.link_integrity_service.update_links(
            orig_document_dir_relative,
            completed_document_dir_relative
        )

        self.obsidian_vault_filesystem_service.remove_empty_directories()


        #self.unarchive_task_documents.execute(task_id)




        self.task_hierarchy_changed_publisher.publish()
        selected_domain_id = self.app_query.get_selected_domain_id()
        selected_task_id = self.task_selection_manager.get_selected_task(selected_domain_id)
        self.task_selection_changed_publisher.publish(selected_task_id)
