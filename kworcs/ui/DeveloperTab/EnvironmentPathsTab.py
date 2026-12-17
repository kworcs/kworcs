from tkinter import ttk, StringVar

from kworcs.application.ApplicationServices.Environment import Environment
from kworcs.application.ApplicationServices.EnvironmentPaths import EnvironmentPaths
from kworcs.application.i18n.Localizer import AppLocalizer
from kworcs.domain.stateless_services.Obsidian.VaultPathService import VaultPathService


class EnvironmentPathsTab(ttk.Frame):
    def __init__(
            self,
            parent,
            env_paths: EnvironmentPaths,
            vault_path_service: VaultPathService,
            localizer: AppLocalizer,
            env : Environment,
    ):
        super().__init__(parent)
        self.env_paths = env_paths
        self.vault_path_service = vault_path_service
        self.localizer = localizer
        self.env = env
        self._create_widgets()
        self._layout_widgets()

    def _add_environment_property(self, key: str, label_text: str, value: str):
        row = len(self._env_vars)

        ttk.Label(
            self.env_vars_frame,
            text=label_text,
        ).grid(row=row, column=0, sticky="w", padx=(10, 5), pady=3)

        var = StringVar(value=value)

        ttk.Entry(
            self.env_vars_frame,
            textvariable=var,
            state="readonly",
        ).grid(row=row, column=1, sticky="ew", padx=(5, 10), pady=3)

        self._env_vars[key] = var

    def _create_widgets(self):
        self.env_vars_frame = ttk.LabelFrame(
            self,
            text=self.localizer.t(
                "tabs.admin.app_properties_tab.environment_properties.title"
            )
        )

        self._env_vars = {}

        self._add_environment_property(
            "environment",
            self.localizer.t(
                "tabs.admin.app_properties_tab.environment_properties.environment"
            ),
            str(self.env.value),
        )

        self.app_paths_frame = ttk.LabelFrame(
            self,
            text=self.localizer.t(
                "tabs.admin.app_properties_tab.app_paths.title"
            )
        )

        self._path_vars = {}

        self._add_path(
            "app_config",
            self.localizer.t("tabs.admin.app_properties_tab.app_paths.app_config"),
            str(self.env_paths.app_config_path),
        )

        self._add_path(
            "database",
            self.localizer.t("tabs.admin.app_properties_tab.app_paths.database"),
            str(self.env_paths.database_path),
        )

        self._add_path(
            "obsidian_vault",
            self.localizer.t("tabs.admin.app_properties_tab.app_paths.obsidian_vault"),
            str(self.vault_path_service.vault_fspath()),
        )

        self._add_path(
            "log_dir",
            self.localizer.t("tabs.admin.app_properties_tab.app_paths.log_dir"),
            str(self.env_paths.log_dir),
        )



    def _add_path(self, key: str, label_text: str, value: str):
        row = len(self._path_vars)

        ttk.Label(
            self.app_paths_frame,
            text=label_text,
        ).grid(row=row, column=0, sticky="w", padx=(10, 5), pady=3)

        var = StringVar(value=value)

        ttk.Entry(
            self.app_paths_frame,
            textvariable=var,
            state="readonly",
        ).grid(row=row, column=1, sticky="ew", padx=(5, 10), pady=3)

        self._path_vars[key] = var

    def _layout_widgets(self):
        self.pack(fill="both", expand=True)

        self.env_vars_frame.pack(fill="x", padx=10, pady=10)
        self.env_vars_frame.columnconfigure(1, weight=1)

        self.app_paths_frame.pack(fill="x", padx=10, pady=10)
        self.app_paths_frame.columnconfigure(1, weight=1)

