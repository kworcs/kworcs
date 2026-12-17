import os
from dataclasses import dataclass
from pathlib import Path

from kworcs.application.ApplicationServices.Environment import Environment


PERSISTENCE_ROOT = Path("/persistence")
PERSISTENCE_MARKER = PERSISTENCE_ROOT / ".kworcs-persistence"

def kworcs_persistence_available() -> bool:
    return (
        PERSISTENCE_ROOT.is_mount()
        and
        PERSISTENCE_MARKER.is_file()
    )

def kworcs_user_data_dir() -> Path:
    if kworcs_persistence_available():
        return PERSISTENCE_ROOT
    return Path.home() / ".local" / "share"

@dataclass
class EnvironmentPaths:
    _application_data_dir : Path

    def __init__(self, environment: Environment):
        home_local_share = Path.home() / ".local" / "share"
        match environment:
            case Environment.USER: self._application_data_dir = kworcs_user_data_dir() / "kworcs"
            case Environment.STAGE: self._application_data_dir = kworcs_user_data_dir() / "kworcs_stage"
            case Environment.DEV: self._application_data_dir = home_local_share / "kworcs_dev"
            case Environment.TEST:
                count = 1
                folder_exists = True
                tempDir = ""
                while folder_exists:
                    tempDir = f"/tmp/Kworcs_test_data/test_{count}"
                    folder_exists = os.path.isdir(tempDir)
                    count += 1
                os.makedirs(tempDir)
                self._application_data_dir = Path(tempDir)
        os.makedirs(self._application_data_dir, exist_ok=True)

    @property
    def application_data_dir(self): return self._application_data_dir
    @property
    def database_path(self): return self._application_data_dir / "data.sqlite"
    @property
    def app_config_path(self): return self._application_data_dir / "app_config.yml"
    @property
    def log_config_path(self): return self._application_data_dir / "log_config.yml"
    @property
    def log_dir(self): return self._application_data_dir / "logs"
    @property
    def timebox_document_state_dir(self): return self._application_data_dir / "timebox_document_state_dir"