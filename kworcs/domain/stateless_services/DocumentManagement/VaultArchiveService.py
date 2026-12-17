from dataclasses import dataclass
from pathlib import Path

from kworcs.domain.stateless_services.Obsidian.VaultPathService import VaultPathService
from kworcs.domain.stateless_services.DocumentManagement.VaultFilesystemService import VaultFilesystemService
from kworcs.infrastructure.config.AppConfig import AppConfig


@dataclass(frozen=True)
class VaultArchiveService:
    vault_path_service: VaultPathService
    obsidian_vault_filesystem_service : VaultFilesystemService
    app_config : AppConfig

    def archive(self, task_folder: Path, task_name: str) -> Path:
        (archive_root, relative_path) = self._calculate_archive_path(task_folder, task_name)
        archive_path = archive_root / relative_path
        archive_path.parent.mkdir(parents=True, exist_ok=True)
        self.obsidian_vault_filesystem_service.rename(task_folder, archive_path)
        return relative_path

    def _calculate_archive_path(self, task_folder: Path, task_name: str) -> Path:
        vault_base_dir = self.vault_path_service.vault_fspath()
        archive_root = vault_base_dir / "Completed"
        document_root = vault_base_dir / self.app_config.active_folder_in_obsidian_vault
        relative_path = task_folder.relative_to(document_root)
        #archive_relative = relative_path / f"{task_name}_archive"
        #return (archive_root, archive_relative)
        return (archive_root, relative_path)

    def unarchive(self, task_folder: Path, task_name: str) -> Path:
        (archive_path, relative_path) = self._calculate_archive_path(task_folder, task_name)

        task_folder.parent.mkdir(parents=True, exist_ok=True)
        #archive_path.rename(task_folder)
        self.obsidian_vault_filesystem_service.rename(archive_path, task_folder)
