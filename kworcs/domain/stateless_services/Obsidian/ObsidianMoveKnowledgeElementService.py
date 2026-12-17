from dataclasses import dataclass
from pathlib import Path

from kworcs.domain.stateless_services.Obsidian.VaultPathService import VaultPathService
from kworcs.domain.stateless_services.DocumentManagement.WikiLinkGeneralUpdateService import WikiLinkGeneralUpdateService
from kworcs.domain.stateless_services.DocumentManagement.VaultFilesystemService import VaultFilesystemService
from kworcs.domain.use_case_facades.AppQuery import AppQuery
from kworcs.infrastructure.config.AppConfig import AppConfig


@dataclass(frozen=True)
class ObsidianMoveKnowledgeElementService:
    app_config : AppConfig
    vault_path_service : VaultPathService
    app_query : AppQuery
    wiki_link_general_update_service : WikiLinkGeneralUpdateService
    obsidian_vault_filesystem_service: VaultFilesystemService

    def execute(self, orig_knowledgebase_folder_path_in_vault, new_knowledgebase_folder_path_in_vault):

        if not self._is_valid_move(
            orig_knowledgebase_folder_path_in_vault,
            new_knowledgebase_folder_path_in_vault
        ): return

        base = self.vault_path_service.knowledgebase_root_fspath()
        old_path = base / orig_knowledgebase_folder_path_in_vault
        new_path = base / new_knowledgebase_folder_path_in_vault

        # todo: improve logging
        if old_path.exists() and not new_path.exists():
            new_path.parent.mkdir(parents=True, exist_ok=True)
            self.obsidian_vault_filesystem_service.rename(old_path, new_path)

        root = self.app_config.active_folder_in_obsidian_vault
        self.wiki_link_general_update_service.update_links(
            str(Path(root) / orig_knowledgebase_folder_path_in_vault),
            str(Path(root) / new_knowledgebase_folder_path_in_vault)
        )

    def _is_valid_move(
            self,
            orig_knowledgebase_folder_path_in_vault,
            new_knowledgebase_folder_path_in_vault
    ) -> bool:

        orig_path = Path(orig_knowledgebase_folder_path_in_vault)
        new_path = Path(new_knowledgebase_folder_path_in_vault)

        # Cannot move a task onto itself.
        if orig_path == new_path:
            return False

        # Cannot move a task into its own subtree.
        try:
            new_path.relative_to(orig_path)
            return False
        except ValueError:
            pass

        return True
