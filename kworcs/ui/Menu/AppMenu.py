from dataclasses import dataclass, field
from tkinter import simpledialog

from kworcs.application.ApplicationServices.Environment import Environment
from kworcs.application.ApplicationServices.ThemeMgr import ThemeMgr
from kworcs.application.Events.publishers.TaskHierarchyChangedPublisher import TaskHierarchyChangedPublisher
from kworcs.application.i18n.Localizer import AppLocalizer, VaultLocalizer
from kworcs.domain.event_publishers.AdminModeChangedEventPublisher import AdminModeChangedEventPublisher
from kworcs.domain.event_publishers.AppEndedPublisher import AppEndedPublisher
from kworcs.domain.events.AdminModeChanged import AdminModeChanged
from kworcs.domain.events.TextImportedToNewRoot import TextImportedToNewRoot
from kworcs.domain.events.TextImportedToSelectedTask import TextImportedToSelectedTask
from kworcs.domain.events.ThemeChanged import ThemeChanged
from kworcs.domain.use_case_facades.AppQuery import AppQuery
from kworcs.domain.use_case_facades.UseCases import UseCases
from kworcs.infrastructure.database.repositories.ReadModelService import ReadModelService
from kworcs.ui.Menu.RecentKBDocumentsMenu import RecentKBDocumentsMenu
from kworcs.ui.Menu.RecentTasksMenu import RecentTasksMenu
from kworcs.ui.dialogs.AboutDialog import AboutDialog
from kworcs.ui.dialogs.LanguageSelectionDialog import AppLanguageSelectionDialog, VaultLanguageSelectionDialog
from kworcs.ui.dialogs.ImportTextDialog import ImportTextDialog
from kworcs.ui.lib.WidgetFactory import WidgetFactory
import tkinter as tk

@dataclass
class AppMenu(tk.Menu):
    parent: tk.Tk
    app_query: AppQuery
    use_cases: UseCases
    app_localizer: AppLocalizer
    vault_localizer: VaultLocalizer
    read_model_service: ReadModelService
    widget_factory: WidgetFactory
    env: Environment
    admin_tab_changed_publish : AdminModeChangedEventPublisher
    theme_mgr: ThemeMgr
    app_ended_publisher: AppEndedPublisher
    task_hierarchy_changed_publisher : TaskHierarchyChangedPublisher
    # admin_tab_visible: bool = field(init=False, default=False)

    def __post_init__(self):
        # Initialise the tk.Menu
        super().__init__(self.parent, tearoff=False)

        self.admin_mode = self.app_query.get_persisted_admin_mode()

        self._menu_labels: list[tuple[tk.Menu, int, str]] = []
        self._create_app_menu()
        self._register_app_menu_event_bindings()

    # ------------------------------------------------------------------
    # App Menu construction
    # ------------------------------------------------------------------
    def _create_app_menu(self):
        self.root_menu = tk.Menu(
            self, #.parent,
            tearoff=False,
        )

        # File

        self.file_menu = self._add_cascade(
            self.root_menu,
            "menu.file.title",
        )

        self.import_text_hierarchy_to_root_index = self._add_command(
            self.file_menu,
            "menu.file.import_text_hierarchy_to_new_root",
            command_str="<<ImportTextToNewRoot>>",
        )

        self.import_text_hierarchy_to_selected_task_index = self._add_command(
            self.file_menu,
            "menu.file.import_text_hierarchy_to_selected_task",
            command_str="<<ImportTextToSelectedTask>>",
        )

        # self.export_index = self._add_command(
        #     self.file_menu,
        #     "menu.file.export_text_hierarchy",
        #     command_str="<<ExportTextHierarchy>>",
        # )

        self.uncomplete_index = self._add_command(
            self.file_menu,
            "menu.file.uncomplete_task",
            command_str="<<UncompleteTask>>",
        )

        # File -> Test data

        if self.env in [Environment.STAGE, Environment.DEV]:
            self.test_data_menu = self._add_cascade(
                self.file_menu,
                "menu.file.test_data.title",
            )

            self.ABC123_index = self._add_command(
                self.test_data_menu,
                "menu.file.test_data.ABC123",
                command_str="<<ImportTestData_ABC123>>",
            )

        # File -> Settings

        self.settings_menu = self._add_cascade(
            self.file_menu,
            "menu.file.settings.title",
        )

        self.app_language_settings_index = self._add_command(
            self.settings_menu,
            "menu.file.settings.app_language_settings.title",
            command=self.open_app_language_dialog,
        )

        self.vault_language_settings_index = self._add_command(
            self.settings_menu,
            "menu.file.settings.vault_language_settings.title",
            command=self.open_vault_language_dialog,
        )

        # File -> Settings -> Theme

        self.theme_menu = self._add_cascade(
            self.settings_menu,
            "menu.file.settings.theme_settings.title",
        )

        self.ui_theme = tk.StringVar(
            value=self.app_query.get_ui_theme()
        )

        # File -> Exit

        self.exit_index = self._add_command(
            self.file_menu,
            "menu.file.exit",
            command_str="<<Exit>>",
        )

        # Recent

        self.recent_tasks_menu: RecentTasksMenu = self.widget_factory.create(
            RecentTasksMenu,
            parent=self.root_menu,
        )
        self.recent_tasks_menu.refresh()

        self.recent_kb_documents_menu: RecentKBDocumentsMenu = self.widget_factory.create(
            RecentKBDocumentsMenu,
            parent=self.root_menu,
        )
        self.recent_kb_documents_menu.refresh()

        # Domain

        self.domains_menu = self._add_cascade(
            self.root_menu,
            "menu.domain.title",
        )

        self.handle_domains_changed()

        # View

        self.view_menu = self._add_cascade(
            self.root_menu,
            "menu.view.title",
        )

        self.show_domain_explorer_var = tk.BooleanVar(value=False)
        self.show_domain_explorer_index = self._add_checkbutton(
            self.view_menu,
            "menu.view.show_domain_explorer.title",
            variable=self.show_domain_explorer_var,
            command_str="<<ToggleDomainExplorerDialog>>",
        )
        self.setup_domain_explorer_menu_item_tick()

        self.show_completed_var = tk.BooleanVar(value=False)
        self.show_completed_index = self._add_checkbutton(
            self.view_menu,
            "menu.view.show_completed.title",
            variable=self.show_completed_var,
            command_str="<<ToggleShowCompleted>>",
        )

        # Help

        self.help_menu = self._add_cascade(
            self.root_menu,
            "menu.help.title",
        )

        self.about_index = self._add_command(
            self.help_menu,
            "menu.help.about.title",
            command_str="<<DisplayAboutDialog>>",
        )

        #self.admin_tab_visible = self.app_query.get_persisted_admin_mode()
        self.show_completed_tasks = False  # default at app start

        self.show_admin_settings = tk.BooleanVar(value=False)
        self.show_admin_settings.set(
            self.app_query.get_persisted_admin_mode()
        )
        self.admin_settings_index = self._add_checkbutton(
            self.help_menu,
            "menu.help.admin_settings.title",
            variable=self.show_admin_settings,
            command=self.toggle_admin_tab,
        )

        self.init_admin_tab()

        #self["menu"] = self.root_menu

    def init_admin_tab(self):
        self.admin_tab_changed_publish.publish(
            self.app_query.get_persisted_admin_mode()
        )

    def _register_app_menu_event_bindings(self):
        self.bind("<<ImportTextToNewRoot>>", self._on_import_text_to_new_root)
        self.bind("<<ImportTextToSelectedTask>>", self._on_import_text_to_selected_task)

        # self.bind("<<ExportTextHierarchy>>", self._on_export_text_hierarchy)
        self.bind("<<UncompleteTask>>", self._on_uncomplete_Task)
        self.bind("<<Exit>>", self._on_exit)
        self.bind("<<DisplayAboutDialog>>", self._on_display_about_dialog)
        self.bind("<<ToggleDomainExplorerDialog>>", self._on_toggle_domain_explorer_dialog)
        self.bind("<<ToggleShowCompleted>>", self._on_toggle_show_completed)
        self.bind("<<ImportTestData_ABC123>>", self._on_import_text_data_abc123)

    # ------------------------------------------------------------------
    # Add-er util functions
    # ------------------------------------------------------------------
    def _add_cascade(self, parent: tk.Menu, i18n_key: str) -> tk.Menu:
        """
        Add a cascade menu with its translated label immediately.

        The index is recorded so the label can later be refreshed when
        the application language changes.
        """

        menu = tk.Menu(parent, tearoff=False)
        parent.add_cascade(
            label=self.app_localizer.t(i18n_key),
            menu=menu,
        )

        index = parent.index("end")

        self._menu_labels.append(
            (parent, index, i18n_key)
        )

        return menu

    def _add_command(
            self,
            parent: tk.Menu,
            i18n_key: str,
            *,
            command_str: str | None = None,
            command=None,
    ) -> int:
        if command_str is not None:
            callback = lambda event_name=command_str: (
                self.event_generate(event_name)
            )
        elif command is not None:
            callback = command
        else:
            raise ValueError(
                "Either command_str or command must be provided."
            )

        parent.add_command(
            label=self.app_localizer.t(i18n_key),
            command=callback,
        )

        index = parent.index("end")

        self._menu_labels.append(
            (parent, index, i18n_key)
        )

        return index

    def _add_domain_menu(self, menu):
        domain_hierarchy = self.read_model_service.get_domain_hierarchy()
        if domain_hierarchy:
            for node in domain_hierarchy:
                self._add_domain_node_menu(menu, node)

    def _add_checkbutton(
            self,
            parent: tk.Menu,
            i18n_key: str,
            *,
            variable: tk.BooleanVar,
            command_str: str | None = None,
            command=None,
    ) -> int:
        if command_str is not None:
            callback = lambda event_name=command_str: (
                self.event_generate(event_name)
            )
        elif command is not None:
            callback = command
        else:
            raise ValueError("Either command_str or command must be provided.")

        parent.add_checkbutton(
            label=self.app_localizer.t(i18n_key),
            variable=variable,
            command=callback,
        )

        index = parent.index("end")

        self._menu_labels.append(
            (parent, index, i18n_key)
        )

        return index

    def _add_domain_node_menu(self, menu, node):
        if node.children:
            submenu = tk.Menu(menu, tearoff=False)
            # Assignment target for this node.
            submenu.add_command(
                label=node.name,
                command=lambda domain_id=node.id:
                self._set_domain(domain_id),
            )
            submenu.add_separator()
            for child in node.children:
                self._add_domain_node_menu(submenu, child)
            menu.add_cascade(label=node.name, menu=submenu)

        else:
            menu.add_command(
                label=node.name,
                command=lambda domain_id=node.id:
                self._set_domain(domain_id),
            )



    def _all_menus(self) -> tuple[tk.Menu, ...]:
        return (
            self.root_menu,
            self.file_menu,
            self.settings_menu,
            self.theme_menu,
            #self.recent_menu,
            self.recent_tasks_menu.menu,
            self.recent_kb_documents_menu.menu,
            self.help_menu,
        )

    def configure_theme_menu_style(self):
        self.theme_menu.delete(0, tk.END)
        for theme_name in self.theme_mgr.get_theme_names():
            background, foreground = self.theme_mgr.get_theme_menu_colours(theme_name)
            self.theme_menu.add_radiobutton(
                label=self.theme_mgr.THEME_LABELS.get(
                    theme_name,
                    theme_name,
                ),
                variable=self.ui_theme,
                value=theme_name,
                command=self.on_ui_theme_menu_item_selected,
                background=background,
                foreground=foreground,
                activebackground=background,
                activeforeground=foreground,
            )

    def toggle_admin_tab(self):
        self.use_cases.toggle_admin_mode()



    # ------------------------------------------------------------------
    # "handle_" Event handling
    # ------------------------------------------------------------------
    def handle_domains_changed(self, event=None):
        print("GuiRoot::handle_domains_changed")
        self.domains_menu.delete(0, tk.END)
        self._add_domain_menu(self.domains_menu)

    def handle_recent_tasks_changed(self, event=None):
        self.recent_tasks_menu.refresh()

    def handle_recent_kb_docs_changed(self, event=None):
        self.recent_kb_documents_menu.refresh()

    def handle_recent_kb_documents_changed(self, event=None):
        self.recent_kb_documents_menu.refresh()

    def handle_admin_mode_changed(self, event: AdminModeChanged):
        print("GuiRoot::handle_admin_mode_changed")
        self.show_admin_settings.set(
            event.admin_mode
        )

    def handle_theme_changed(self, event: ThemeChanged):
        for menu in self._all_menus():
            menu.configure(background=event.theme_cols.background, foreground=event.theme_cols.foreground)
        self.configure_theme_menu_style()



    def handle_text_imported_to_selected_task(self, event: TextImportedToSelectedTask):
        self.use_cases.import_text_as_tasks_to_selected_task(event.text)
        self.task_hierarchy_changed_publisher.publish()

    def handle_text_imported_to_new_root(self, event: TextImportedToNewRoot):
        self.use_cases.import_text_as_new_root(event.text)
        self.task_hierarchy_changed_publisher.publish()

    # ------------------------------------------------------------------
    # "_on" Event handling
    # ------------------------------------------------------------------
    def _on_import_text_to_new_root(self, event=None):
        # ImportTextDialog(parent=self.parent, mode="new_root")
        # self.app_menu: AppMenu = self.widget_factory.create(
        #     AppMenu,
        #     self,
        # )
        self.widget_factory.create(
            ImportTextDialog,
            parent=self.parent, mode="new_root"
        )

    def _on_import_text_to_selected_task(self, event=None):
        #ImportTextDialog(parent=self.parent, mode="import_here")
        self.widget_factory.create(
            ImportTextDialog,
            parent=self.parent, mode="import_here"
        )


    def on_ui_theme_menu_item_selected(self):
        self.theme_mgr.set_theme(self.ui_theme.get())

    def _on_toggle_domain_explorer_dialog(self, event=None):
        self.use_cases.toggle_domain_explorer_visible()
        self.setup_domain_explorer_menu_item_tick()

    def setup_domain_explorer_menu_item_tick(self):
        self.show_domain_explorer_var.set(
            self.app_query.app_state_repo.get_domain_explorer_visible()
        )

    def open_app_language_dialog(self):
        AppLanguageSelectionDialog(
            self,
            self.app_query, self.use_cases, self.app_localizer,
            title_i18n_string="dialog.language_selection.app_language.title"
        )

    def open_vault_language_dialog(self):
        VaultLanguageSelectionDialog(
            self,
            self.app_query, self.use_cases, self.vault_localizer,
            title_i18n_string="dialog.language_selection.vault_language.title"
        )
    def _on_uncomplete_Task(self, event=None):
        task_id = int(
            simpledialog.askstring(
                self.app_localizer.t("dialog.uncomplete_task.title"),
                self.app_localizer.t("dialog.uncomplete_task.prompt"),
            )
        )
        if task_id:
            self.use_cases.uncomplete_task(task_id)

    def _on_exit(self, event=None):
        self.app_ended_publisher.publish()

    def _on_import_text_data_abc123(self, event=None):
        from kworcs.test_data.test_data import create_dataset_ABC123
        create_dataset_ABC123(
            self.use_cases,
            self.app_query
        )

    def _on_display_about_dialog(self, event=None):
        AboutDialog(self.parent, self.app_localizer)

    def _on_toggle_show_completed(self, event=None):
        self.use_cases.toggle_show_completed()

    def refresh_language(self):
        translator = self.app_localizer.t
        for menu, index, key in self._menu_labels:
            menu.entryconfigure(index, label=translator(key))
