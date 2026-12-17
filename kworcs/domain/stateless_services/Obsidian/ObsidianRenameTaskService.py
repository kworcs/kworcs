import os
from dataclasses import dataclass
from pathlib import Path

from kworcs.domain.stateful_services.TimeboxManager import TimeboxManager
from kworcs.domain.stateless_services.Obsidian.TimeboxStatePathUpdateService import TimeboxStatePathUpdateService
from kworcs.domain.stateless_services.DocumentManagement.WikiLinkGeneralUpdateService import WikiLinkGeneralUpdateService
from kworcs.domain.stateless_services.Obsidian.VaultPathService import VaultPathService
from kworcs.domain.stateless_services.DocumentManagement.VaultFilesystemService import VaultFilesystemService
from kworcs.domain.use_case_facades.AppQuery import AppQuery
from kworcs.infrastructure.config.AppConfig import AppConfig


@dataclass(frozen=True)
class ObsidianRenameTaskService:
    config : AppConfig
    vault_path_service : VaultPathService
    app_query: AppQuery
    wiki_update_general_update_service : WikiLinkGeneralUpdateService
    obsidian_vault_filesystem_service: VaultFilesystemService
    timebox_manager : TimeboxManager
    timebox_state_path_update_service : TimeboxStatePathUpdateService

    def execute(self, task_id, orig_task_folder_in_vault, orig_task_name, new_name):

        self.update_task_name_in_documents(orig_task_folder_in_vault, orig_task_name, new_name)
        old_path = Path(orig_task_folder_in_vault)
        old_path_str = str(old_path)
        new_path = old_path.parent / new_name
        if os.path.exists(new_path):
            raise FileExistsError(f"Destination already exists: {new_path}")
        new_path_str = str(new_path)
        #old_path.rename(new_path)
        self.obsidian_vault_filesystem_service.rename(old_path, new_path)
        base = self.vault_path_service.vault_fspath()
        self.wiki_update_general_update_service.update_links(
            str(Path(old_path_str).relative_to(base)),
            str(Path(new_path_str).relative_to(base))
        )

        active_task_id = self.timebox_manager.get_active_task()
        if active_task_id is not None:
            self.timebox_state_path_update_service.update_domain_path(
                active_task_id,
                self.timebox_manager.timebox_id,
                old_path_str, new_path_str,
                self.vault_path_service.task_active_root_fspath()
            )

    def update_task_name_in_documents(
            self,
            orig_task_folder_in_vault: str,
            orig_task_name: str,
            new_name: str,
    ) -> None:
        folder = Path(orig_task_folder_in_vault)

        old_upper = orig_task_name.upper()
        new_upper = new_name.upper()

        for md_file in folder.rglob("*.md"):
            with md_file.open("r", encoding="utf-8") as f:
                lines = f.readlines()

            if not lines:
                continue

            lines[0] = lines[0].replace(old_upper, new_upper)

            with md_file.open("w", encoding="utf-8") as f:
                f.writelines(lines)