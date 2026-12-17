from dataclasses import dataclass
from pathlib import Path

from kworcs.domain.stateless_services.file_system.FilesystemService import FilesystemService


@dataclass
class TimeboxDocumentStateFilesystemService(FilesystemService):
    timebox_document_state_dir: Path

    def __post_init__(self):
        if self.timebox_document_state_dir is None:
            raise ValueError(
                "Timebox document state directory must not be None"
            )

        self.timebox_document_state_dir = (
            Path(self.timebox_document_state_dir).resolve()
        )

    @property
    def allowed_root(self) -> Path:
        return self.timebox_document_state_dir