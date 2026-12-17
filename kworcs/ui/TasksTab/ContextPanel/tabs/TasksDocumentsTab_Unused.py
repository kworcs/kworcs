import logging
from pathlib import Path
from tkinter import messagebox, simpledialog, ttk

from kworcs.application.i18n.Localizer import AppLocalizer
from kworcs.domain.stateless_services.Obsidian.VaultPathService import ObsidianPathService
from kworcs.domain.stateless_services.DocumentManagement.VaultFilesystemService import VaultFilesystemService
from kworcs.domain.stateless_services.Obsidian.ObsidianDocumentLaunchService import ObsidianDocumentLaunchService
from kworcs.ui.KnowledgebaseTab.ContextPanel.tabs.DocumentsListContextMenu import DocumentsContextMenu


class TasksDocumentsTab(ttk.Frame):
    def __init__(
        self,
        parent: ttk.Frame,
        localizer: AppLocalizer,
        vault_path_service: ObsidianPathService,
        obsidian_vault_filesystem_service: VaultFilesystemService,
        document_launch_service: ObsidianDocumentLaunchService,
    ):
        super().__init__(parent)

        self.logger = logging.getLogger(__name__)
        self.localizer = localizer
        self.vault_path_service = vault_path_service
        self.obsidian_vault_filesystem_service = obsidian_vault_filesystem_service
        self.document_launch_service = document_launch_service

        self.domain_id = None
        self.knowledgebase_folder_id = None

        self._build_ui()

        self.context_menu = DocumentsContextMenu(
            parent=self,
            localizer=self.localizer,
            on_open=self.open_selected_document,
        )

    # ------------------------------------------------------------------
    # UI
    # ------------------------------------------------------------------

    def _build_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        self.toolbar = ttk.Frame(self)
        self.toolbar.grid(row=0, column=0, sticky="ew", padx=4, pady=4)
        self.documents_table = ttk.Treeview(
            self,
            columns=("name",),
            show="headings",
            selectmode="browse",
        )
        self.documents_table.heading("name", text=self._get_text("tabs.workspace.context.documents"))
        self.documents_table.column("name", anchor="w", stretch=True)
        self.documents_table.grid(row=1, column=0, sticky="nsew", padx=4, pady=(0, 4))

        self.scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.documents_table.yview)
        self.scrollbar.grid(row=1, column=1, sticky="ns", pady=(0, 4))
        self.documents_table.configure( yscrollcommand=self.scrollbar.set )
        self.documents_table.bind("<Double-1>", self._on_double_click)
        self.documents_table.bind("<Button-3>", self._on_right_click)

        self.create_button = ttk.Button(
            self.toolbar,
            text=self._get_text("tabs.workspace.context.create_md_document"),
            command=self.create_document,
        )
        self.create_button.pack(side="bottom")

    # ------------------------------------------------------------------
    # Loading and listing
    # ------------------------------------------------------------------

    def load(self, domain_id: int, knowledgebase_folder_id: int):
        self.domain_id = domain_id
        self.knowledgebase_folder_id = knowledgebase_folder_id
        self.refresh()

    def refresh(self):
        self.documents_table.delete(*self.documents_table.get_children())
        if self.domain_id is None or self.knowledgebase_folder_id is None:
            return
        folder_path = self.vault_path_service.knowledgebase_fspath(
            self.domain_id, self.knowledgebase_folder_id,
        )

        try:
            documents = sorted(
                (
                    path
                    for path in folder_path.iterdir()
                    if path.is_file()
                    and path.suffix.lower() == ".md"
                ),
                key=lambda path: path.name.casefold(),
            )
        except FileNotFoundError:
            # The folder may have been removed or not yet created.
            self.logger.warning(
                "Knowledgebase folder does not exist: %s",
                folder_path,
            )
            return
        except OSError:
            self.logger.exception(
                "Could not list knowledgebase documents in %s",
                folder_path,
            )
            messagebox.showerror(
                self._get_text("general_terms.error"),
                self._get_text(
                    "tabs.workspace.context.documents_load_failed"
                ),
                parent=self,
            )
            return

        for document in documents:
            self.documents_table.insert(
                parent="",
                index="end",
                iid=document.name,
                values=(document.name,),
            )

    # ------------------------------------------------------------------
    # Create
    # ------------------------------------------------------------------

    def create_document(self):
        if self.domain_id is None or self.knowledgebase_folder_id is None:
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

        folder_path = (
            self.vault_path_service.knowledgebase_fspath(
                self.domain_id, self.knowledgebase_folder_id,
            )
        )
        document_path = folder_path / filename

        try:
            self.obsidian_vault_filesystem_service.create_file(document_path)
        except FileExistsError:
            messagebox.showwarning(
                self._get_text("general_terms.warning"),
                self._get_text(
                    "tabs.workspace.context.document_already_exists"
                ),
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
                self._get_text(
                    "tabs.workspace.context.document_create_failed"
                ),
                parent=self,
            )
            return

        self.refresh()

        # Select the newly created document.
        if self.documents_table.exists(filename):
            self.documents_table.selection_set(filename)
            self.documents_table.focus(filename)
            self.documents_table.see(filename)

    # ------------------------------------------------------------------
    # Open
    # ------------------------------------------------------------------

    def open_selected_document(self):
        if self.domain_id is None or self.knowledgebase_folder_id is None:
            return

        selection = self.documents_table.selection()
        if not selection:
            return

        document_name = selection[0]

        self.document_launch_service.execute_knowledgebase_document(
            domain_id=self.domain_id,
            knowledgebase_folder_id=self.knowledgebase_folder_id,
            document_id=document_name,
        )

    # ------------------------------------------------------------------
    # Events
    # ------------------------------------------------------------------

    def _on_double_click(self, event):
        row_id = self.documents_table.identify_row(event.y)
        if not row_id:
            return

        self.documents_table.selection_set(row_id)
        self.documents_table.focus(row_id)
        self.open_selected_document()

    def _on_right_click(self, event):
        row_id = self.documents_table.identify_row(event.y)
        if not row_id:
            return

        self.documents_table.selection_set(row_id)
        self.documents_table.focus(row_id)

        self.context_menu.show(event)

    # ------------------------------------------------------------------
    # Language
    # ------------------------------------------------------------------

    def refresh_language(self):
        self.create_button.configure(
            text=self._get_text("tabs.workspace.context.create_md_document")
        )
        self.documents_table.heading(
            "name", text=self._get_text("tabs.workspace.context.documents"),
        )

    def _get_text(self, key: str) -> str:
        return self.localizer.t(key)