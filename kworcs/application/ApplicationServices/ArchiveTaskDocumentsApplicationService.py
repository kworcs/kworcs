from dataclasses import dataclass
from pathlib import Path

from kworcs.domain.stateless_services.DocumentManagement.VaultFilesystemService import VaultFilesystemService

from kworcs.domain.stateless_services.Obsidian.VaultPathService import VaultPathService
from kworcs.domain.stateless_services.DocumentManagement.WikiLinkArchiveUpdateService import WikiLinkArchiveUpdateService
from kworcs.infrastructure.database.repositories.AppStateRepo import AppStateRepo
from kworcs.infrastructure.database.repositories.TaskRepo import TaskRepo

"""
@CONTRACT AS002 ArchiveTaskDocumentsApplicationService
@USER_STORY
    When a task is completed, its associated documents folder in the vault is moved to the Vault Archive location while ensuring all knowledge base links remain valid.
@GUARANTEES:
    G001: Task documents are moved to the Vault Archive location.
    G002: Original folder hierarchy is preserved.
    G003: Document content is preserved.
    G004: Knowledge base links remain valid after archival.
@PRE_CONDITIONS
    PC001: The task has an associated vault folder.
    PC002: The target archive location is available.
    PC003: The vault folder is configured in app_config
@DOMAIN_POST_CONDITIONS
    DC001: The task folder has transitioned to archive.
@APPLICATION_POST_CONDITIONS
    AC001: The archive path mirrors the original vault ancestor hierarchy.
@RISKS
    R001: A misconfigured application_root in app_config, could result in unintended deletes
"""
@dataclass(frozen=True)
class ArchiveTaskDocumentsApplicationService:
    vault_path_service : VaultPathService
    link_integrity_service : WikiLinkArchiveUpdateService
    #vault_archive_service : VaultArchiveService
    obsidian_vault_filesystem_service: VaultFilesystemService
    app_state : AppStateRepo
    task_repo : TaskRepo

    def execute(self, task_id, orig_document_dir, completed_document_dir):
        self.obsidian_vault_filesystem_service.move(orig_document_dir, completed_document_dir)
        vault_root_dir = self.vault_path_service.vault_fspath()
        orig_document_dir_relative = Path(orig_document_dir).relative_to(vault_root_dir)
        completed_document_dir_relative = Path(completed_document_dir).relative_to(vault_root_dir)
        self.link_integrity_service.update_links(
            orig_document_dir_relative,
            completed_document_dir_relative
        )

        # domain_id = self.app_state.get_selected_domain_id()
        # task_folder_vault_dir = self.vault_path_service.document_dir_vaultpath(domain_id, task_id)
        # task_folder_fs_dir = self.vault_path_service.document_dir_fspath(domain_id, task_id)
        # task_name = self.task_repo.get_task_name(task_id)
        # if os.path.exists(task_folder_fs_dir):
        #     archive_relative = self.vault_archive_service.archive(task_folder_fs_dir, task_name)
        #     old_root_relative = str(task_folder_vault_dir)
        #     new_root_relative = str(Path("Completed") / archive_relative)
        #     self.link_integrity_service.update_links(old_root_relative, new_root_relative)

    def _calculate_archive_path(self, task_folder: Path) -> Path:
        vault_base_dir = self.vault_path_service.vault_fspath()
        archive_root = vault_base_dir / "Completed"
        document_root = vault_base_dir / "Active"
        relative_path = task_folder.relative_to(document_root)
        #archive_relative = relative_path / f"{task_name}_archive"
        #return (archive_root, archive_relative)
        return (archive_root, relative_path)

    # def execute(self, task_id):
    #     domain_id = self.app_state.get_selected_domain_id()
    #     task_folder_vault_dir = self.vault_path_service.document_dir_vaultpath(domain_id, task_id)
    #     task_folder_fs_dir = self.vault_path_service.document_dir_fspath(domain_id, task_id)
    #     task_name = self.task_repo.get_task_name(task_id)
    #     if os.path.exists(task_folder_fs_dir):
    #         archive_relative = self.vault_archive_service.archive(task_folder_fs_dir, task_name)
    #         old_root_relative = str(task_folder_vault_dir)
    #         new_root_relative = str(Path("Completed") / archive_relative)
    #         self.link_integrity_service.update_links(old_root_relative, new_root_relative)