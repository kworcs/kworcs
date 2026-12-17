

@dataclass
class DocumentResult:
    success: bool
    document_id: int | None
    error: str | None