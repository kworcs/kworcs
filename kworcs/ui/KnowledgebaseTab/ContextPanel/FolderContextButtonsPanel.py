import logging
from pathlib import Path
from tkinter import ttk, messagebox, simpledialog

from kworcs.application.i18n.Localizer import AppLocalizer
from kworcs.domain.stateless_services.DocumentManagement.KnowledgebaseDocumentCreationService import \
    KnowledgebaseDocumentCreationService
from kworcs.domain.stateless_services.Obsidian.ObsidianDocumentLaunchService import ObsidianDocumentLaunchService
from kworcs.domain.stateless_services.Obsidian.VaultPathService import VaultPathService
from kworcs.domain.stateless_services.DocumentManagement.VaultFilesystemService import VaultFilesystemService
from kworcs.domain.use_case_facades.UseCases import UseCases
from kworcs.ui.lib.ContextSection import ContextSection


class FolderContextButtonsPanel(ContextSection):
    def __init__(
        self,
        parent: ttk.Frame,
        localizer: AppLocalizer,
        use_cases: UseCases,
        vault_path_service: VaultPathService,
        obsidian_vault_filesystem_service: VaultFilesystemService,
        document_launch_service: ObsidianDocumentLaunchService,
        knowledgebase_document_creation_service: KnowledgebaseDocumentCreationService
    ):
        super().__init__(parent)
        self.logger = logging.getLogger(__name__)
        self.localizer = localizer
        self.use_cases = use_cases
        self.vault_path_service = vault_path_service
        self.obsidian_vault_filesystem_service = obsidian_vault_filesystem_service
        self.document_launch_service = document_launch_service
        self.knowledgebase_document_creation_service = knowledgebase_document_creation_service

        self.knowledgebase_folder_id = None
        self.documents_tab_content = None

        self.create_button = self.add_button(
            text=self._get_text("tabs.workspace.context.create_md_document"),
            command=self._create_document,
        )

    def load(self, knowledgebase_folder_id: int, documents_tab_content):
        self.knowledgebase_folder_id = knowledgebase_folder_id
        self.documents_tab_content=documents_tab_content
        #self.refresh()

    # ------------------------------------------------------------------
    # Operations
    # ------------------------------------------------------------------

    def _create_document(self):
        if self.knowledgebase_folder_id is None:
            return

        filename = simpledialog.askstring(
            self._get_text("tabs.workspace.context.create_md_document"),
            self._get_text("tabs.workspace.context.document_name_prompt"),
            parent=self,
        )

        if filename is None:
            return

        filename = filename.strip()
        if not filename:
            return

        # Accept a base name or a filename ending in .md.
        if not filename.lower().endswith(".md"):
            filename += ".md"

        # Documents are direct children of the selected folder.
        # Do not accept paths or directory separators.
        if (
                Path(filename).name != filename
                or "/" in filename
                or "\\" in filename
        ):
            messagebox.showerror(
                self._get_text("general_terms.error"),
                self._get_text("tabs.workspace.context.invalid_document_name"),
                parent=self,
            )
            return

        folder_path = self.vault_path_service.knowledgebase_fspath(self.knowledgebase_folder_id)
        document_path = folder_path / filename

        try:
            self.knowledgebase_document_creation_service.execute(self.knowledgebase_folder_id, document_path)

        except FileExistsError:
            messagebox.showwarning(
                self._get_text("general_terms.warning"),
                self._get_text("tabs.workspace.context.document_already_exists"),
                parent=self,
            )
            return
        except (OSError, PermissionError):
            self.logger.exception(
                "Could not create knowledgebase document: %s",
                document_path,
            )
            messagebox.showerror(
                self._get_text("general_terms.error"),
                self._get_text("tabs.workspace.context.document_create_failed"),
                parent=self,
            )
            return

        #self.refresh()

        # TODO: persist folder selected document

        # Select the newly created document.
        if self.documents_tab_content.documents_table.exists(filename):
            self.documents_tab_content.documents_table.selection_set(filename)
            self.documents_tab_content.documents_table.focus(filename)
            self.documents_tab_content.documents_table.see(filename)

        self.documents_tab_content.refresh()

    def _get_text(self, key: str) -> str:
        return self.localizer.t(key)