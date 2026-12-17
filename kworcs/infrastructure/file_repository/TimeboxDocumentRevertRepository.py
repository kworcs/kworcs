import traceback
from dataclasses import asdict, dataclass
from pathlib import Path
import json

from kworcs.application.ApplicationServices.EnvironmentPaths import EnvironmentPaths

# resulting JSON file:
#
# {
#     "log": {
#         "prior_exists": true,
#         "backup_path": "/home/steven/.local/share/taccu/backups/123-log.md",
#         "y_sha256": "1b8b7d3d..."
#     },
#     "reference": {
#         "prior_exists": false,
#         "backup_path": "/home/steven/.local/share/taccu/backups/123-reference.md",
#         "y_sha256": "e3f1ab91..."
#     }
# }


@dataclass
class DocumentState:
    prior_exists: bool
    backup_path: str
    orig_path: str
    y_sha256: str


@dataclass
class TimeboxDocumentState:
    workbook: DocumentState
    journal: DocumentState
    reference: DocumentState


class TimeboxDocumentRevertRepository:

    def __init__(self, environment_paths : EnvironmentPaths):
        self.runtime_dir = Path(environment_paths.timebox_document_state_dir)
        self.runtime_dir.mkdir(parents=True, exist_ok=True)

    def _dirpath(self, task_id: int, timebox_id: int) -> Path:
        dirpath = Path(self.runtime_dir) / str(task_id) / str(timebox_id)
        dirpath.mkdir(parents=True, exist_ok=True)
        return dirpath

    def _filepath(self, task_id: int, timebox_id: int) -> Path:
        return self._dirpath(task_id, timebox_id) / f"DocumentStateCapture.json"

    def write(self, task_id: int, timebox_id: int, state: TimeboxDocumentState) -> None:
        #try:
        filepath = self._filepath(task_id, timebox_id)

        with filepath.open("w", encoding="utf-8") as f:
            dict = asdict(state)
            json.dump(dict, f, indent=4)
        #except Exception as e:
        #    print(type(e).__name__)
        #    print(e)
        #    traceback.print_exc()
        #    print(state)
        #    print(type(state))
        #    raise

    def read(self, task_id: int, timebox_id: int) -> TimeboxDocumentState:
        fp = self._filepath(task_id, timebox_id)
        if not fp.exists():
            return None

        with fp.open("r", encoding="utf-8") as f:
            data = json.load(f)

        return TimeboxDocumentState(
            workbook=DocumentState(**data["workbook"]),
            journal=DocumentState(**data["journal"]),
            reference=DocumentState(**data["reference"]),
        )

    def delete(self, timebox_id: int) -> None:
        self._filepath(timebox_id).unlink(missing_ok=True)