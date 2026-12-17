import logging
import subprocess
import tkinter as tk

from dataclasses import dataclass, field
from pathlib import Path
from tkinter import messagebox, ttk


from kworcs.application.ApplicationServices.Environment import Environment
from kworcs.application.ApplicationServices.EnvironmentPaths import EnvironmentPaths
from kworcs.application.ApplicationServices.ThemeMgr import ThemeMgr
from kworcs.application.Events.AppEnded import AppEnded
from kworcs.application.Events.ObsidianNotInstalled import ObsidianNotInstalled
from kworcs.application.Events.ObsidianVaultNotConfigured import ObsidianVaultNotConfigured
from kworcs.application.Events.ErrorEvent import ErrorEvent
from kworcs.application.Events.LanguageChanged import LanguageChanged
from kworcs.application.Events.ObsidianRestartRequired import ObsidianRestartRequired
from kworcs.application.i18n.Localizer import AppLocalizer, VaultLocalizer
from kworcs.application.i18n.Pfälzisch_dialect.DialectTransformer import DialectTransformer
from kworcs.domain.events.AdminModeChanged import AdminModeChanged
from kworcs.domain.events.ThemeChanged import ThemeChanged
from kworcs.domain.fsm.TaskManagerFSMDispatcher import TaskManagerFSMDispatcher
from kworcs.domain.stateful_services.AbsenceDetectionService import AbsenceDetectionService
from kworcs.domain.stateless_services.DocumentManagement.KnowledgebaseDocumentService import \
    KnowledgebaseDocumentService
from kworcs.domain.stateless_services.Obsidian.VaultPathService import VaultPathService
from kworcs.domain.stateless_services.temporal_normalisation.PopulateDateManagerDates import AvailablePeriods
from kworcs.domain.use_case_facades.AppQuery import AppQuery
from kworcs.domain.use_case_facades.PostFsmUseCases import PostFsmUseCases
from kworcs.domain.use_case_facades.UseCases import UseCases

from kworcs.infrastructure.bootstrap.version import get_version
from kworcs.infrastructure.config.AppConfig import AppConfig
from kworcs.infrastructure.database.repositories.KnowledgebaseDocumentOwnershipRepo import \
    KnowledgebaseDocumentOwnershipRepo
from kworcs.infrastructure.database.repositories.ReadModelService import ReadModelService
from kworcs.infrastructure.database.repositories.TimeboxRepo import TimeboxRepo
from kworcs.infrastructure.events.EventBus import EventBus

from kworcs.ui.DeveloperTab.DatabaseViewerTab import DatabaseViewerTab
from kworcs.ui.DeveloperTab.DatabaseViewerTab import TableView

from kworcs.ui.DeveloperTab.AdminTab import AdminTab
from kworcs.ui.KnowledgebaseTab.KnowledgebaseTab import KnowledgebaseTab
from kworcs.ui.Menu.AppMenu import AppMenu

from kworcs.ui.WorkTab.WorkTab import WorkTab

from kworcs.ui.lib.WidgetFactory import WidgetFactory


@dataclass
class GuiRoot(tk.Tk):
    app_config: AppConfig
    app_query: AppQuery
    use_cases: UseCases
    app_localizer: AppLocalizer
    vault_localizer: VaultLocalizer
    fsm_dispatcher: TaskManagerFSMDispatcher
    post_fsm_use_cases: PostFsmUseCases
    absence_detection_service: AbsenceDetectionService
    env_paths: EnvironmentPaths
    env: Environment
    widget_factory: WidgetFactory
    timebox_repo: TimeboxRepo
    read_model_service: ReadModelService
    event_bus : EventBus
    knowledgebase_document_service : KnowledgebaseDocumentService
    vault_path_service : VaultPathService
    knoweldgebase_document_ownership_repo: KnowledgebaseDocumentOwnershipRepo
    theme_mgr: ThemeMgr

    period_lists: AvailablePeriods = field(init=False, default=None)

    app_menu = None

    def __post_init__(self):
        super().__init__(className="kworcs")
        #self.app_menu = None
        self.logger = logging.getLogger(__name__)

        self.theme_mgr.initialise()
        print("After initialise:", self.theme_mgr.style.layout("Kworcs.DocumentsTreeview"))

        self._resize_after_id = None
        self._import_payload: dict | None = None



        self.build_gui()

        self.protocol("WM_DELETE_WINDOW", self.on_shutdown)
        self.root_frame.after(0, self.init_metrics)

    # ------------------------------------------------------------------
    # GUI construction
    # ------------------------------------------------------------------

    def build_gui(self):
        self.withdraw()

        # Configure window title

        version = get_version()
        app_name = self.app_localizer.t("app.name", version=version)

        if self.env == Environment.USER:
            self.title(app_name)
        else:
            self.title(
                f"{app_name} {self.get_env_string(self.env)}"
            )

        # Create_root_content

        self._create_root_content()

        # Bind_gui_events

        self.bind("<<ImportTextHierarchy>>", self._on_import_text_hierarchy)
        self.bind("<Configure>", self.on_window_size_configure)

        # self.work_notebook.bind("<<NotebookTabChanged>>", self._on_tab_changed)

        # Create_app_menu

        self.app_menu: AppMenu = self.widget_factory.create(
            AppMenu,
            self,
        )

        self["menu"] = self.app_menu.root_menu

        # this ensures the theme is correctly applied, especially to the knowledgebase documents tab, which had an outline problem if this is not called here.
        theme_name = self.theme_mgr.style.theme_use()
        self.theme_mgr.style.theme_use(theme_name)

    def _create_root_content(self):
        self.rowconfigure(0, weight=1)
        self.columnconfigure(0, weight=1)
        self.root_frame = ttk.Frame(self, style="Content.TFrame")
        self.root_frame.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        self.root_frame.rowconfigure(0, weight=1)
        self.root_frame.columnconfigure(0, weight=1)
        self.main_notebook = ttk.Notebook(self.root_frame)
        self.main_notebook.grid(row=0, column=0, sticky="nsew")

        # Work tab

        self.work_frame = ttk.Frame(self.main_notebook)

        self.work_tab: WorkTab = self.widget_factory.create(
            WorkTab,
            self.work_frame,
        )

        self.main_notebook.add(
            self.work_frame,
            text="Work"
        )

        self.work_tab.grid(
            row=0,
            column=0,
            sticky="nsew",
        )

        self.work_frame.rowconfigure(0, weight=1)
        self.work_frame.columnconfigure(0, weight=1)

        # Knowledgebase tab

        self.knowledgebase_frame = ttk.Frame(self.main_notebook)

        print("Before KnowledgebaseTab/TreeView:", self.theme_mgr.style.layout("Kworcs.DocumentsTreeview"))

        self.knowledge_tab:KnowledgebaseTab = self.widget_factory.create(
            KnowledgebaseTab,
            self.knowledgebase_frame,
        )

        self.main_notebook.add(
            self.knowledgebase_frame,
            text="Knowledgebase"
        )

        self.knowledge_tab.grid(
            row=0,
            column=0,
            sticky="nsew",
        )

        self.knowledgebase_frame.rowconfigure(0, weight=1)
        self.knowledgebase_frame.columnconfigure(0, weight=1)

        # Admin tab

        self.admin_frame = ttk.Frame(self.main_notebook)

        self.admin_tab:AdminTab = self.widget_factory.create(
            AdminTab,
            self.admin_frame,
        )

        self.main_notebook.add(
            self.admin_frame,
            text="Admin" # self.localizer("tabs.knowledgebase")
        )

        self.admin_tab.grid(
            row=0,
            column=0,
            sticky="nsew",
        )

        self.admin_frame.rowconfigure(0, weight=1)
        self.admin_frame.columnconfigure(0, weight=1)

        if not self.app_query.get_persisted_admin_mode():
            self.main_notebook.hide(self.admin_frame)


    # ------------------------------------------------------------------
    # Use case invocations
    # ------------------------------------------------------------------

    def init_metrics(self):
        self.use_cases.populate_period_records()
        self.use_cases.set_current_time_periods()
        self.use_cases.timebox_temporal_normalisation()
        self.use_cases.update_temporal_model()
        self.use_cases.populate_date_manager_records()

        self.handle_language_changed()
        self.refresh_language()



    def save_window_size(self):
        width = self.winfo_width()
        height = self.winfo_height()
        x = self.winfo_x()
        y = self.winfo_y()

        (old_width, old_height, old_x, old_y) = self.app_query.get_persisted_window_dimensions_and_position()

        if (width, height, x, y) != (old_width, old_height, old_x, old_y):
            self.use_cases.persist_window_dimensions_and_position(
                width, height, x, y,
            )

        self._resize_after_id = None

    # ------------------------------------------------------------------
    # Internationalisation
    # ------------------------------------------------------------------

    def refresh_language(self):
        self.app_menu.refresh_language()

        self.work_tab.setup_tab_titles()
        self.work_tab.refresh_language()

    # ------------------------------------------------------------------
    # Tabs
    # ------------------------------------------------------------------

    def _set_domain(self, domain_id):
        self.use_cases.set_selected_domain(domain_id)
        self.work_tab.domain_panel.refresh()

    # ------------------------------------------------------------------
    # Dialogs / notifications
    # ------------------------------------------------------------------

    def _open_folder(self, path: str):
        try:
            subprocess.run(
                ["xdg-open", path]
            )
        except Exception:
            pass

    def _copy_to_clipboard(self, text: str):
        self.clipboard_clear()
        self.clipboard_append(text)
        self.update()


    # ------------------------------------------------------------------
    # Misc
    # ------------------------------------------------------------------

    def get_env_string(self, env):
        match env:
            case Environment.USER:
                return "user"
            case Environment.STAGE:
                return "stage"
            case Environment.DEV:
                return "dev"
            case Environment.TEST:
                return "test"


    # ------------------------------------------------------------------
    # "on_" Event handling
    # ------------------------------------------------------------------

    def on_shutdown(self):
        if self.app_query.get_fsm_state() != "IDLE":
            result = messagebox.askyesno(
                self.app_localizer.t("dialog.exit.title"),
                self.app_localizer.t(
                    "dialog.exit.msg",
                    state=self.app_query.get_fsm_state(),
                )
            )
            if not result:
                return
        try:
            if self.app_query.get_fsm_state() != "IDLE":
                self.post_fsm_use_cases.end_timebox()
        finally:
            self.destroy()

    def on_window_size_configure(self, event):
        if self._resize_after_id:
            self.after_cancel(
                self._resize_after_id
            )

        self._resize_after_id = self.after(
            200,
            self.save_window_size,
        )

    def _on_tab_changed(self, event):
        notebook = event.widget
        selected_tab_id = notebook.select()
        if not selected_tab_id:return
        selected_tab = notebook.nametowidget(selected_tab_id)
        if not isinstance(selected_tab, DatabaseViewerTab): return
        inner_notebook = selected_tab.notebook
        inner_tab_id = inner_notebook.select()
        if not inner_tab_id: return
        inner_tab = inner_notebook.nametowidget(inner_tab_id)
        if isinstance(inner_tab, TableView):
            inner_tab._load_data()

    def _on_import_text_hierarchy(self, event: tk.Event):
        payload = self._import_payload
        if not payload:
            raise RuntimeError(self.app_localizer.t("dialog.import_payload_missing.msg"))
        text = payload["text"]
        self.use_cases.import_text_as_new_root(text)
        #self.work_tab.planning_tab.tasks_panel.refresh_tree()

    # ------------------------------------------------------------------
    # "handle_" Event handling
    # ------------------------------------------------------------------

    def handle_app_dimensions_changed(self, event):
        print("GuiRoot::handle_app_dimensions_changed")
        geometry_string = (
            f"{event.window_size_width}"
            f"x{event.window_size_height}"
            f"+{int(event.window_x_pos) - 5}"
            f"+{int(event.window_y_pos) - 62}"
        )
        self.geometry(geometry_string)

    def handle_obsidian_not_installed(self, event: ObsidianNotInstalled):
        print("GuiRoot::handle_obsidian_not_installed")
        msg = self.app_localizer.t("dialog.notifications.obsidian_not_installed.msg")

        dialog = tk.Toplevel(self)

        dialog.title(
            self.app_localizer.t("dialog.notifications.obsidian_not_installed.title")
        )

        dialog.geometry("520x260")
        dialog.resizable(False, False)

        label = ttk.Label(dialog, text=msg, justify="left", wraplength=500,)

        label.pack(padx=10, pady=10)

        button_frame = ttk.Frame(dialog)

        button_frame.pack(pady=10)

        ttk.Button(
            button_frame,
            text=self.app_localizer.t("dialog.notifications.obsidian_not_installed.btn_copy_download_link_title"),
            command=lambda: self._copy_to_clipboard("https://obsidian.md"),
        ).pack(side="left", padx=5)

        ttk.Button(
            button_frame,
            text=self.app_localizer.t("dialog.notifications.obsidian_not_installed.btn_close"),
            command=dialog.destroy,
        ).pack(side="left", padx=5)

    def handle_obsidian_vault_not_configured(self, event: ObsidianVaultNotConfigured):
        print("GuiRoot::handle_obsidian_vault_not_configured")
        vaultpath = (
            Path(self.env_paths.application_data_dir)
            / self.app_config.obsidian_vault_name
        )

        msg = self.app_localizer.t(
            "dialog.notifications.obsidian_vault_not_configured.msg",
            vaultpath=vaultpath,
        )

        dialog = tk.Toplevel(self)

        dialog.title(
            self.app_localizer.t("dialog.notifications.obsidian_vault_not_configured.title")
        )

        dialog.geometry("600x300")
        dialog.resizable(False, False)

        label = ttk.Label(
            dialog,
            text=msg, justify="left", wraplength=580
        )

        label.pack(padx=10, pady=10)

        button_frame = ttk.Frame(dialog)

        button_frame.pack(pady=10)

        ttk.Button(
            button_frame,
            text=self.app_localizer.t("dialog.notifications.obsidian_vault_not_configured.btn_open_folder"),
            command=lambda: self._open_folder(
                str(vaultpath)
            ),
        ).pack(side="left",padx=5)

        ttk.Button(
            button_frame,
            text=self.app_localizer.t("dialog.notifications.obsidian_vault_not_configured.btn_copy_path"),
            command=lambda: self._copy_to_clipboard(
                str(vaultpath)
            ),
        ).pack(side="left", padx=5)

        ttk.Button(
            button_frame,
            text=self.app_localizer.t("dialog.notifications.obsidian_vault_not_configured.btn_open_obsidian_vault_picker"),
            command=lambda: subprocess.run(["xdg-open", "obsidian://choose-vault"]),
        ).pack(side="left",padx=5)

        ttk.Button(
            button_frame,
            text=self.app_localizer.t("dialog.notifications.obsidian_vault_not_configured.btn_close"),
            command=dialog.destroy,
        ).pack(side="left", padx=5)

    def handle_obsidian_restart_required(self, event: ObsidianRestartRequired):
        print("GuiRoot::handle_obsidian_restart_required")
        msg = self.app_localizer.t("dialog.notifications.obsidian_restart_required.msg")

        dialog = tk.Toplevel(self)

        dialog.title(
            self.app_localizer.t("dialog.notifications.obsidian_restart_required.title")
        )

        dialog.geometry("600x250")
        dialog.resizable(False, False)

        label = ttk.Label(dialog, text=msg, justify="left", wraplength=580)

        label.pack(padx=10, pady=10)

        ttk.Button(
            dialog,
            text=self.app_localizer.t("dialog.notifications.obsidian_restart_required.btn_close"),
            command=dialog.destroy,
        ).pack(pady=10)

    def handle_language_changed(self, event: LanguageChanged = None):
        print("GuiRoot::handle_language_changed")
        app_dialect = self.app_query.app_config.app_dialect

        if app_dialect:
            dialect_transformer = DialectTransformer(app_dialect)
            self.app_localizer.setLanguageAndDialect(
                self.app_config.app_language,
                dialect_transformer=dialect_transformer,
            )
        else:
            self.app_localizer.setLanguageAndDialect(self.app_config.app_language)

        vault_dialect = self.app_query.app_config.vault_dialect

        if vault_dialect:
            dialect_transformer = DialectTransformer(vault_dialect)
            self.vault_localizer.setLanguageAndDialect(
                self.app_config.vault_language,
                dialect_transformer=dialect_transformer,
            )
        else:
            self.vault_localizer.setLanguageAndDialect(self.app_config.vault_language)

        self.refresh_language()

    def handle_admin_tab_visibility_change(self, event: AdminModeChanged):
        #def init_admin_tab(self):
        if event.admin_mode:
            self.main_notebook.add(
                self.admin_frame,
                text=self.app_localizer.t(
                    "tabs.developer.title"
                ),
            )
        else:
            self.main_notebook.hide(self.admin_frame)
    # ------------------------------------------------------------------
    # Error handling
    # ------------------------------------------------------------------

    def handle_error_event(self, event: ErrorEvent):
        print("GuiRoot::handle_error_event")
        message = event.message

        if event.traceback:
            message += f"\n\n{event.traceback}"

        dialog = tk.Toplevel(self)

        dialog.title(event.title)
        dialog.transient(self)
        dialog.wait_visibility()
        dialog.grab_set()
        dialog.focus_set()

        dialog.minsize(600, 350)

        frame = ttk.Frame(dialog, padding=10)
        frame.pack(fill="both", expand=True)
        label = ttk.Label(frame, text=event.message, wraplength=760)
        label.pack(fill="x", pady=(0, 10))

        text_frame = ttk.Frame(frame)
        text_frame.pack(fill="both", expand=True)

        scrollbar = ttk.Scrollbar(text_frame, orient="vertical")
        scrollbar.pack(side="right", fill="y")

        text = tk.Text(text_frame, wrap="none", yscrollcommand=scrollbar.set)
        text.pack(side="left", fill="both",expand=True)
        scrollbar.configure(command=text.yview)

        text.insert("1.0",message)
        text.configure(state="disabled")

        button_frame = ttk.Frame(frame)
        button_frame.pack(fill="x", pady=(10, 0))

        ttk.Button(
            button_frame, text="Copy to Clipboard", command=lambda: self._copy_to_clipboard(message),
        ).pack(side="left")

        ttk.Button(
            button_frame, text="Close", command=dialog.destroy
        ).pack(side="right")

        dialog.protocol("WM_DELETE_WINDOW", dialog.destroy)
        dialog.wait_window()

    def handle_theme_changed(self, event: ThemeChanged):
        self.configure(
            background=self.theme_mgr.style.lookup(
                "TFrame",
                "background",
            ),
        )

    def handle_app_ended(self, event: AppEnded):
        self.destroy()

    # ------------------------------------------------------------------
    # Commented out
    # ------------------------------------------------------------------

    # Dynamic menus
    # def handle_recent_tasks_changed(self, event=None):
    #     print("GuiRoot::handle_recent_tasks_changed")
    #     self.recent_tasks_menu.refresh()

    # def on_recent_item_selected(domain_id : int, task_id: int):
    #     self.use_cases.set_selected_task(task_id, domain_id)
    #     self.use_cases.fsm_dispatch_start_selected_task()
    #
    # self.recent_menu.delete(0, tk.END)
    # count = self.app_config.number_of_recently_used_items
    # items = self.app_query.get_recently_used_items(count)
    # for item in items:
    #     self.recent_menu.add_command(
    #         label=f" {self.app_query.get_projection_nodepath(item.domain_id, join_str =" / ")} / {item.name}",
    #         command=partial(
    #             on_recent_item_selected,
    #             item.domain_id,
    #             item.task_id,
    #         ),
    #     )




    # def _on_export_text_hierarchy(self, event=None):
    #     def export_hierarchy(db_path: str) -> str:
    #         conn = sqlite3.connect(db_path)
    #         try:
    #             cursor = conn.cursor()
    #             cursor.execute("SELECT id, name, parent_id FROM tasks")
    #             rows = cursor.fetchall()
    #             tasks_by_parent = {}
    #             for node_id, name, parent_id in rows:
    #                 tasks_by_parent.setdefault(parent_id, []).append(
    #                     (node_id, name)
    #                 )
    #
    #             def build_hierarchy(parent_id, level=0):
    #                 result = ""
    #                 for node_id, name in sorted(
    #                     tasks_by_parent.get(parent_id, []), key=lambda item: item[1],
    #                 ):
    #                     result += "\t" * level + name + "\n"
    #                     result += build_hierarchy(node_id, level + 1)
    #                 return result
    #             return build_hierarchy(None)
    #
    #         finally:
    #             conn.close()


    # def toggle_admin_tab(self):
    #     if self.admin_tab_visible:
    #         self.notebook.hide(self.developer_tab)
    #         self.admin_tab_visible = False
    #     else:
    #         self.notebook.add(
    #             self.developer_tab,
    #             text=self.app_localizer.t(
    #                 "tabs.developer.title"
    #             ),
    #         )
    #         self.admin_tab_visible = True
    #
    #     self.app_query.app_state_repo.set_flag(
    #         "admin_tab_visible",
    #         self.admin_tab_visible,
    #     )
