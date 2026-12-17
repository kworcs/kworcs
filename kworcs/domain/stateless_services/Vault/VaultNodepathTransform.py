import os
from dataclasses import dataclass
from kworcs.domain.stateful_services.TimeboxManager import TimeboxManager
from kworcs.domain.stateless_services.Obsidian.VaultPathService import VaultPathService
from kworcs.domain.stateless_services.DocumentManagement.VaultFilesystemService import VaultFilesystemService
from kworcs.domain.stateless_services.Obsidian.TimeboxStatePathUpdateService import TimeboxStatePathUpdateService
from kworcs.domain.stateless_services.DocumentManagement.WikiLinkGeneralUpdateService import WikiLinkGeneralUpdateService
from kworcs.domain.stateless_services.Vault.VaultRoot import VaultRoot


@dataclass
class VaultNodepathTransform:
    vault_path_service: VaultPathService
    obsidian_vault_filesystem_service: VaultFilesystemService
    wiki_update_general_update_service: WikiLinkGeneralUpdateService
    timebox_manager: TimeboxManager
    timebox_state_path_update_service: TimeboxStatePathUpdateService

    def execute(self, vault_root : VaultRoot, orig_logical_path, new_logical_path):

        root_fsdirs = {
            VaultRoot.TASK_ACTIVE:
                self.vault_path_service.task_active_root_fspath(),
            VaultRoot.TASK_COMPLETED:
                self.vault_path_service.task_completed_root_fspath(),
            VaultRoot.KNOWLEDGEBASE:
                self.vault_path_service.knowledgebase_root_fspath(),
        }

        root_vaultdirs = {
            VaultRoot.TASK_ACTIVE:
                self.vault_path_service.tasks_active_root(),
            VaultRoot.TASK_COMPLETED:
                self.vault_path_service.tasks_completed_root(),
            VaultRoot.KNOWLEDGEBASE:
                self.vault_path_service.knowledgebase_root(),
        }

        root_vaultdir = root_vaultdirs[vault_root]
        root_fsdir = root_fsdirs[vault_root]

        orig_vaultpath = root_vaultdir / orig_logical_path
        new_vaultpath = root_vaultdir / new_logical_path

        orig_fspath = root_fsdir / orig_logical_path
        new_fspath = root_fsdir / new_logical_path

        # the path to move only exists in one of Active and Completed
        if not os.path.exists(orig_fspath): return

        if os.path.exists(new_fspath):
            raise FileExistsError(f"Destination already exists: {new_fspath}")

        self.obsidian_vault_filesystem_service.rename_path(orig_fspath, new_fspath)

        self.wiki_update_general_update_service.update_links(orig_vaultpath, new_vaultpath)

        if vault_root in [VaultRoot.TASK_ACTIVE, VaultRoot.TASK_COMPLETED]:
            active_task_id = self.timebox_manager.get_active_task()
            if active_task_id is not None:
                self.timebox_state_path_update_service.update_domain_path(
                    active_task_id,
                    self.timebox_manager.timebox_id,
                    orig_vaultpath, new_vaultpath,
                    self.vault_path_service.vault_fspath()
                )
