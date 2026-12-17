import logging
from tkinter import ttk

from kworcs.application.ApplicationServices.Environment import Environment
from kworcs.application.ApplicationServices.EnvironmentPaths import EnvironmentPaths
from kworcs.application.i18n.Localizer import AppLocalizer
from kworcs.application.Logging.LogManager import LogManager, LogSource
from kworcs.domain.stateless_services.Obsidian.VaultPathService import VaultPathService
from kworcs.domain.use_case_facades.UseCases import UseCases
from kworcs.infrastructure.database.DbConnection import DbConnection
from kworcs.infrastructure.database.repositories.AppStateRepo import AppStateRepo
from kworcs.infrastructure.database.repositories.PeriodRepo import PeriodRepo
from kworcs.ui.DeveloperTab.DatabaseViewerTab import DatabaseViewerTab
from kworcs.ui.DeveloperTab.DbAdminTab import DbAdminTab
from kworcs.ui.DeveloperTab.EnvironmentPathsTab import EnvironmentPathsTab
from kworcs.ui.DeveloperTab.LogTab import LogTab
from kworcs.ui.DeveloperTab.SessionsTab import SessionsTab


class LogView:

    def __init__(self, tab, source=None, min_level=None):

        self.tab = tab
        self.source = source
        self.min_level = min_level
        self.index = 0

class AdminTab(ttk.Frame):
    def __init__(
            self,
            parent : ttk.Notebook,
            db_conn : DbConnection,
            log_manager : LogManager,
            env_paths : EnvironmentPaths,
            use_cases : UseCases,
            app_state_repo : AppStateRepo,
            localizer : AppLocalizer,
            period_repo: PeriodRepo,
            vault_path_service: VaultPathService,
            env : Environment
    ):
        super().__init__(parent)
        self.parent = parent
        self.db_conn = db_conn
        self.log_manager = log_manager
        self.env_paths = env_paths
        self.use_cases = use_cases
        self.app_state_repo = app_state_repo
        self.localizer = localizer
        self.period_repo = period_repo
        self.vault_path_service = vault_path_service
        self.env = env

        self._build_ui()

        self.views = [
            LogView(self.log_tab_stdout, source=LogSource.STDOUT),
            LogView(self.log_tab_stderr, source=LogSource.STDERR),
            LogView(self.log_tab_info, min_level=logging.INFO),
            LogView(self.log_tab_debug, min_level=logging.DEBUG),
        ]

    def _build_ui(self):
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.notebook = ttk.Notebook(self)
        self.notebook.grid(row=0, column=0, sticky="nsew",
                           padx=10,  # horizontal offset
                           pady=10  # vertical offset
                           )

        self.log_tab_info = LogTab( self.notebook, self.log_manager, min_level=logging.INFO )
        self.log_tab_debug = LogTab( self.notebook, self.log_manager, min_level=logging.DEBUG )
        self.log_tab_stdout = LogTab( self.notebook, self.log_manager, source=LogSource.STDOUT )
        self.log_tab_stderr = LogTab( self.notebook, self.log_manager, source=LogSource.STDERR )
        self.sessions_tab = SessionsTab( self.parent, self.env_paths )
        self.database_viewer = DatabaseViewerTab( self.parent, self.db_conn )
        self.db_admin_tab = DbAdminTab(self.parent, self.app_state_repo, self.use_cases, self.localizer, self.period_repo)
        self.env_paths_tab = EnvironmentPathsTab(
            self.parent,
            self.env_paths, self.vault_path_service, self.localizer, self.env
        )

        self.notebook.add(self.log_tab_info, text="Info Log")
        self.notebook.add(self.log_tab_debug, text="Debug Logs")
        self.notebook.add(self.log_tab_stdout, text="Log stdout")
        self.notebook.add(self.log_tab_stderr, text="Log stderr")
        self.notebook.add(self.sessions_tab, text="Sessions")
        self.notebook.add(self.database_viewer, text="DB")
        self.notebook.add(self.db_admin_tab, text="DB admin")
        self.notebook.add(self.env_paths_tab, text="Env Paths")

