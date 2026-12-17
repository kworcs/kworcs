from dataclasses import dataclass

@dataclass(frozen=True)
class DomainSelectionChanged:
    domain_id : int
