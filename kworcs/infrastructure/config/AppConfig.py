import os
import shutil
import sys
from dataclasses import asdict, dataclass
import yaml
from importlib import resources
from pathlib import Path
import logging
import locale

from kworcs.application.ApplicationServices.EnvironmentPaths import EnvironmentPaths

LANGUAGE_MAP = {
    "en": "English", "de": "Deutsch"
}

@dataclass
class AppConfig:
    obsidian_vault_name: str
    active_folder_in_obsidian_vault: str
    update_obsidian: bool
    no_obsidian_document_load: bool
    default_timebox_length_seconds: int
    absence_detection_service_threshold_seconds: int
    absence_detection_service_poll_interval_seconds: int
    obsidian_document_edit_location: str
    time_zone: str
    number_of_recently_used_items: int
    workbook_entry_title_hash_indent: int
    app_language: str
    app_dialect: str
    vault_language: str
    vault_dialect: str
    task_tree_row_height: int
    task_tree_indent: int

    def detect_language(self):
        if self.app_language is None:
            locale_code, _ = locale.getlocale()
            if not locale_code: return "English"
            # Swiss German special case
            if locale_code.startswith("de_CH"): return "Schwyzerdütsch"
            language = locale_code.split("_", 1)[0]
            return LANGUAGE_MAP.get(language, "English")
        else: return self.app_language

    def to_dict(self):
        d = asdict(self)
        d.pop("_config_path", None)
        return d

    @classmethod
    def from_dict(cls, data):
        return cls(**data)

    @classmethod
    def from_yaml(cls, yaml_file):
        with Path(yaml_file).open("r", encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}
            return cls.from_dict(data)

    @classmethod
    def merge_missing_keys(cls, defaults: dict, user: dict, path: str = "") -> bool:
        """
        Recursively adds keys from defaults into user.

        Returns True if anything was added.
        """
        changed = False

        for key, value in defaults.items():

            current_path = f"{path}.{key}" if path else key

            if key not in user:
                user[key] = value
                logger = logging.getLogger(__name__)
                logger.warning("Added missing config key '%s'", current_path)
                changed = True

            elif isinstance(value, dict) and isinstance(user[key], dict):
                if cls.merge_missing_keys(value, user[key], current_path):
                    changed = True

        return changed

    @classmethod
    def resolve_test_config(cls):
        test_config_in_src = resources.files("kworcs.infrastructure.config").joinpath("test", "app_config.yml")
        return cls.from_yaml(test_config_in_src)

    @classmethod
    def resolve_dev_config(cls):
        # dev always runs from app.config in src
        dev_config_in_src = resources.files("kworcs.infrastructure.config").joinpath("dev", "app_config.yml")
        return cls.from_yaml(dev_config_in_src)

    @classmethod
    def resolve_stage_config(cls):
        # dev always runs from app.config in src
        stage_config_in_src = resources.files("kworcs.infrastructure.config").joinpath("stage", "app_config.yml")
        return cls.from_yaml(stage_config_in_src)

    @classmethod
    def resolve_installation_config(cls, environment_paths : EnvironmentPaths):
        app_config_in_fs = environment_paths.app_config_path
        if not os.path.exists(environment_paths.app_config_path):
            # create from source config
            app_config_in_src = resources.files("kworcs.infrastructure.config.app").joinpath("app_config.yml")

            # Copy the packaged config on first run
            with (
                app_config_in_src.open("rb") as src,
                app_config_in_fs.open("wb") as dst,
            ):
                shutil.copyfileobj(src, dst)

        return cls.from_yaml(app_config_in_fs)

    def set_selected_app_language(self, language):
        self.app_language = language

    def set_selected_vault_language(self, language):
        self.vault_language = language

    def save(self, environment_paths: EnvironmentPaths):
        config_path = environment_paths.app_config_path
        with Path(environment_paths.app_config_path).open("w", encoding="utf-8") as f:
            data = {
                key: value
                for key, value in self.to_dict().items()
                if not key.startswith("_")
            }
            yaml.safe_dump(
                data,
                f,
                sort_keys=False,
                allow_unicode=True,
                default_flow_style=False
            )

    def set_app_dialect(self, dialect):
        self.app_dialect = dialect

    def set_vault_dialect(self, dialect):
        self.vault_dialect = dialect
