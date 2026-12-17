from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ObsidianTaskPaths:
    vault_dir: Path

    document_dir_fs: Path
    log_fs: Path
    reference_fs: Path
    obsidian_json : Path

    document_dir_vault: str
    log_vault: str
    reference_vault: str

