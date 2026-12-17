from dataclasses import dataclass

from kworcs.application.Events.publishers.DomainHierarchyChangedPublisher import DomainHierarchyChangedPublisher
from kworcs.domain.stateless_services.DocumentManagement.VaultFilesystemService import VaultFilesystemService
from kworcs.domain.stateless_services.Obsidian.VaultPathService import VaultPathService
from kworcs.domain.stateless_services.Vault.VaultRoot import VaultRoot
from kworcs.infrastructure.database.repositories.DomainRepo import DomainRepo


@dataclass(frozen=True)
class AddDomain:
    domain_hierarchy_changed_publisher : DomainHierarchyChangedPublisher
    domain_repo : DomainRepo
    vault_path_service : VaultPathService
    obsidian_vault_filesystem_service : VaultFilesystemService

    def execute(self, parent_domain_id: int, domain_name : str):
        domain_id = self.domain_repo.add_domain(domain_name, parent_domain_id)
        domain_nodepath = self.domain_repo.get_node_path(domain_id)
        root_fsdirs = {
            VaultRoot.TASK_ACTIVE:
                self.vault_path_service.task_active_root_fspath(),
            VaultRoot.TASK_COMPLETED:
                self.vault_path_service.task_completed_root_fspath(),
        }
        for vault_root in [VaultRoot.TASK_ACTIVE]:
            root_fsdir = root_fsdirs[vault_root]
            domain_fs_dir = root_fsdir / domain_nodepath
            self.obsidian_vault_filesystem_service.create_directory(domain_fs_dir)
        self.domain_hierarchy_changed_publisher.publish()