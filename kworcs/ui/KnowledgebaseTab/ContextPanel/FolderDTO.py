from dataclasses import dataclass


@dataclass(frozen=True)
class FolderDTO:
    id: int
    parent_id: int
    name: str
    is_root: bool

