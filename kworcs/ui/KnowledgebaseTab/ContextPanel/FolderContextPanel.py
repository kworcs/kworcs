from tkinter import simpledialog
from tkinter import ttk

from kworcs.application.Events.KnowledgebaseFolderSelectionChanged import KnowledgebaseFolderSelectionChanged
from kworcs.application.i18n.Localizer import AppLocalizer
from kworcs.domain.use_case_facades.AppQuery import AppQuery
from kworcs.domain.use_case_facades.UseCases import UseCases
from kworcs.ui.KnowledgebaseTab.ContextPanel.FolderContextButtonsPanel import FolderContextButtonsPanel
from kworcs.ui.KnowledgebaseTab.ContextPanel.tabs.DocumentsTab import DocumentsTab
from kworcs.ui.lib.ContextPanel import ContextPanel
from kworcs.ui.lib.WidgetFactory import WidgetFactory


class FolderContextPanel(ContextPanel):

    show_documents_tab = True
    show_properties_tab = False
    show_title = True

    def __init__(
        self,
        parent: ttk.Frame,
        app_query: AppQuery,
        use_cases: UseCases,
        localizer: AppLocalizer,
        widget_factory: WidgetFactory
    ):
        super().__init__(parent=parent, localizer=localizer)
        self.documents_tab_content: DocumentsTab = None
        self.folder_context_buttons: FolderContextButtonsPanel = None
        self.knowledgebase_folder_id = None
        self.widget_factory = widget_factory
        self.app_query = app_query
        self.use_cases = use_cases
        self.admin_mode = self.app_query.get_persisted_admin_mode()
        self._build_ui()
        self.build_menu()

    def build_menu(self):
        self._update_menu()

    def _build_ui(self):

        self.documents_tab_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.documents_tab_frame, text=self._get_text("tabs.workspace.context.documents"))
        self.documents_tab_frame.grid_columnconfigure(index=0, weight=1)

        # --------------------------------------------------------------
        # Documents tab
        # --------------------------------------------------------------

        self.documents_tab_content:DocumentsTab = self.widget_factory.create(
            DocumentsTab,
            self.documents_tab_frame
        )
        self.documents_tab_content.grid(row=0, column=0, sticky="nsew", padx=4, pady=4)

        # --------------------------------------------------------------
        # Operations
        # --------------------------------------------------------------
        self.folder_context_buttons:FolderContextButtonsPanel = self.widget_factory.create(
            FolderContextButtonsPanel,
            self.documents_tab_frame
        )

        # self.operations_section = ContextSection(self)
        # self.operations_section.grid(row=2, column=0, sticky="ew", padx=8, pady=4)

        self.folder_context_buttons.grid(row=1, column=0, sticky="ew", padx=4, pady=4)
        self.documents_tab_frame.grid_columnconfigure(0, weight=1)
        self.documents_tab_frame.grid_rowconfigure(0, weight=1)
        self.documents_tab_frame.grid_rowconfigure(1, weight=0)

    def _update_menu(self):
        self.clear_menu()

        self.menu.add_command(label=self._get_text("tabs.workspace.context.rename"), command=self._on_rename)
        self.menu.add_command(label=self._get_text("tabs.workspace.context.move_up"), command=self._on_move_up)

    # ------------------------------------------------------------------
    # Commands
    # ------------------------------------------------------------------

    def _on_rename(self):
        # Get the current task name to pre-fill the dialog
        current_name = self.app_query.get_knowledgebase_folder_name(self.knowledgebase_folder_id)
        # Ask user with pre-filled name
        new_name = simpledialog.askstring(
            self.localizer.t("tabs.tasks.display_panel.dialog.rename_node.title"),
            self.localizer.t("tabs.tasks.display_panel.dialog.rename_node.prompt"),
            initialvalue=current_name  # <-- pre-fills the text box
        )
        if new_name and self.knowledgebase_folder_id is not None:
            self.use_cases.rename_knowledgebase_folder(self.knowledgebase_folder_id, new_name)

    def _on_move_up(self):
        if self.knowledgebase_folder_id is not None:
            self.use_cases.move_knowledgebase_folder_up(self.knowledgebase_folder_id)

    # ------------------------------------------------------------------
    # Load
    # ------------------------------------------------------------------
    def load(self, knowledgebase_folder_id: int):
        self.knowledgebase_folder_id = knowledgebase_folder_id
        context_DTO = self.app_query.get_knowledgebase_folder_context_DTO(knowledgebase_folder_id)
        self.context_DTO = context_DTO
        self.set_title(context_DTO.name)
        self.documents_tab_content.load(
            knowledgebase_folder_id=context_DTO.id,
        )
        self.folder_context_buttons.load(
            knowledgebase_folder_id=context_DTO.id,
            documents_tab_content=self.documents_tab_content
        )
        self._update_menu()

    def handle_knowledgebase_selection_changed(self, event: KnowledgebaseFolderSelectionChanged):
        if event.knowledgebase_folder_id is None:
            self.clear_context()
            return
        self.load(event.knowledgebase_folder_id)

    def clear_context(self):
        self.knowledgebase_folder_id = None
        self.set_title("")
        self.documents_tab_content.clear()
        self.clear_menu()