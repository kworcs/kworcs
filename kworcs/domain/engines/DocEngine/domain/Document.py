from dataclasses import dataclass


@dataclass
class Document:
    id: int
    filename: str
    document_type: str
    document_format: str
    created_at_ms: int
    last_opened_at_ms: int | None
    auto_launch: bool