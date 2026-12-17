import logging
from dataclasses import dataclass
from tkinter import ttk
import tkinter as tk
from kworcs.application.i18n.Localizer import AppLocalizer
from kworcs.domain.stateless_services.Obsidian.VaultPathService import VaultPathService
from kworcs.domain.use_case_facades.AppQuery import AppQuery
from kworcs.interface_adapters.interface_adapters import (
    KB_CTL__ContextPanel_DocumentsTab_DoubleClick__OpenSelectedDocument_03,
    KB_CTL__ContextPanel_DocumentsTab__SelectionChanged_02
)
from kworcs.ui.KnowledgebaseTab.ContextPanel.tabs.DocumentsContextMenu import DocumentsContextMenu
from kworcs.ui.lib.WidgetFactory import WidgetFactory


@dataclass
class DocumentsTab(tk.Frame):
    parent: tk.Misc
    app_localizer: AppLocalizer
    vault_path_service: VaultPathService
    app_query : AppQuery
    widget_factory: WidgetFactory

    kb_ctl__contextpanel_documentstab__selectionchanged_02: KB_CTL__ContextPanel_DocumentsTab__SelectionChanged_02
    kb_ctl__contextpanel_documentstab_doubleclick__openselecteddocument_03: KB_CTL__ContextPanel_DocumentsTab_DoubleClick__OpenSelectedDocument_03

    def __post_init__(self):
        super().__init__(self.parent)
        self.logger = logging.getLogger(__name__)
        self.knowledgebase_folder_id = None
        self._build_ui()
        self.context_menu: DocumentsContextMenu = self.widget_factory.create(
            DocumentsContextMenu, parent=self,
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
            show="", # Hide both headings and the tree column
            selectmode="browse",
            style="Kworcs.DocumentsTreeview"
        )

        self.documents_table.column("name", anchor="w", stretch=True)
        self.documents_table.grid(row=1, column=0, sticky="nsew", padx=4, pady=(0, 4))

        self.scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.documents_table.yview)
        self.scrollbar.grid(row=1, column=1, sticky="ns", pady=(0, 4))
        self.documents_table.configure( yscrollcommand=self.scrollbar.set )
        self.documents_table.bind("<Double-1>", self._on_double_click)
        self.documents_table.bind("<Button-3>", self._on_right_click)
        self.documents_table.bind("<<TreeviewSelect>>", self._on_selection_changed)

        print("Widget style:", self.documents_table.cget("style"))

    # ------------------------------------------------------------------
    # Loading and listing
    # ------------------------------------------------------------------

    def load(self, knowledgebase_folder_id: int):
        self.logger.debug(f"loading knowledgebase_folder_id {knowledgebase_folder_id}")
        self.knowledgebase_folder_id = knowledgebase_folder_id
        self.refresh()

    def refresh(self):
        if self.knowledgebase_folder_id is None: return
        document_dtos = self.app_query.get_folder_document_dtos(self.knowledgebase_folder_id)
        node_path = self.vault_path_service.knowledgebase_logicalpath(self.knowledgebase_folder_id)
        self.documents_table.delete(*self.documents_table.get_children())
        for document in document_dtos:
            self.documents_table.insert(
                parent="",
                index="end",
                iid=str(document.id),
                values=(f"{node_path}/{document.filename}",),
            )

        # this can be used to implement document discovery:
        #
        # # old implementation which reads files directly from folder:
        #
        # folder_path = self.vault_path_service.knowledgebase_fspath(
        #     self.domain_id, self.knowledgebase_folder_id,
        # )
        #
        # try:
        #     documents = sorted(
        #         (
        #             path
        #             for path in folder_path.iterdir()
        #             if path.is_file()
        #             and path.suffix.lower() == ".md"
        #         ),
        #         key=lambda path: path.name.casefold(),
        #     )
        # except FileNotFoundError:
        #     # The folder may have been removed or not yet created.
        #     self.logger.warning(
        #         "Knowledgebase folder does not exist: %s",
        #         folder_path,
        #     )
        #     return
        # except OSError:
        #     self.logger.exception(
        #         "Could not list knowledgebase documents in %s",
        #         folder_path,
        #     )
        #     messagebox.showerror(
        #         self._get_text("general_terms.error"),
        #         self._get_text("tabs.workspace.context.documents_load_failed"),
        #         parent=self,
        #     )
        #     return
        #
        # for document in documents:
        #     self.documents_table.insert(
        #         parent="",
        #         index="end",
        #         iid=document.name,
        #         values=(document.name,),
        #     )




    # ------------------------------------------------------------------
    # Events
    # ------------------------------------------------------------------
    def _on_selection_changed(self, event=None):
        if self.knowledgebase_folder_id is None:
            return

        selection = self.documents_table.selection()

        if not selection:
            return

        document_id = int(selection[0])

        self.kb_ctl__contextpanel_documentstab__selectionchanged_02.controller(
            self.knowledgebase_folder_id,
            document_id,
        )

        assert document_id == self.app_query.get_selected_knowledgebase_document(), f"actual == {document_id} expected == {self.app_query.get_selected_knowledgebase_document()}"

    def _on_double_click(self, event):

        row_id = self.documents_table.identify_row(event.y)
        if not row_id:
            return


        if self.knowledgebase_folder_id is None:
            return

        document_id = int(row_id)

        self.kb_ctl__contextpanel_documentstab_doubleclick__openselecteddocument_03.controller(
            self.knowledgebase_folder_id,
            document_id
        )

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
        pass
        # self.create_button.configure(
        #     text=self._get_text("tabs.workspace.context.create_md_document")
        # )

    def _get_text(self, key: str) -> str:
        return self.app_localizer.t(key)

    def clear(self):
        self.knowledgebase_folder_id = None
        self.refresh()
