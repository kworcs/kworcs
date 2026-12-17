from dataclasses import dataclass


@dataclass()
class RecentItemDto:
    task_id: int
    name: str
    domain_id : int
    @staticmethod
    def from_row(row) -> "RecentItemDto":
        return RecentItemDto(
            task_id=int(row["task_id"]),
            name=row["name"],
            domain_id=row["projection_id"]
        )