from dataclasses import dataclass

from kworcs.domain.stateless_services.DocumentManagement.VaultArchiveService import VaultArchiveService

from kworcs.domain.stateless_services.Obsidian.VaultPathService import VaultPathService
from kworcs.domain.stateless_services.DocumentManagement.WikiLinkArchiveUpdateService import WikiLinkArchiveUpdateService
from kworcs.domain.use_case_facades.AppQuery import AppQuery


@dataclass(frozen=True)
class UnarchiveTaskDocumentsApplicationService:
    vault_path_service : VaultPathService
    link_integrity_service : WikiLinkArchiveUpdateService
    vault_archive_service : VaultArchiveService
    app_query : AppQuery

    def execute(self, task_id):
        domain_id = self.app_query.get_selected_domain_id()
        task_folder = self.vault_path_service.task_fspath(domain_id, task_id)
        task_name = self.app_query.get_task_name(task_id)
        self.vault_archive_service.unarchive(task_folder, task_name)

        domain_and_task_path = self.vault_path_service.task_logicalpath(domain_id, task_id)

        self.link_integrity_service.reverse_update_links(task_path=domain_and_task_path)