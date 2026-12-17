@dataclass
class Heading:
    text: str
    level: int = 1
    timestamp: datetime | None = None