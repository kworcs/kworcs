from dataclasses import dataclass
from typing import Any, Iterable, Mapping


@dataclass(frozen=True, slots=True)
class TaskRow:
    id: int
    name: str
    parent_id: int | None
    projection_id: str
    enable_absence_detection : bool
    is_collapsed: bool

    @classmethod
    def from_row(cls, row: Mapping[str, Any]) -> "TaskRow":
        return cls(
            id=row["id"],
            name=row["name"],
            parent_id=row["parent_id"],
            projection_id=row["projection_id"],
            enable_absence_detection=row["enable_absence_detection"],
            is_collapsed=row["is_collapsed"],
        )


@dataclass(frozen=True)
class NodeDTO:
    id: int
    name: str
    parent_id: int | None
    children: tuple["NodeDTO", ...]
    is_collapsed: bool

# @dataclass(frozen=True, slots=True)
# class TaskHierarchyRow:
#     node: TaskRow
#     level: int
#
#     @classmethod
#     def from_row(cls, row):
#         return cls(
#             node=TaskRow(
#                 id=row["id"],
#                 name=row["name"],
#                 parent_id=row["parent_id"],
#                 projection_id=row["projection_id"],
#                 enable_absence_detection=row["enable_absence_detection"]
#             ),
#             level=row["level"],
#         )
    
# @dataclass(slots=True)
# class ViewNode:
#     id: int
#     name: str
#     parent_id: int | None
#     projection_id: str
#     children: list["ViewNode"]
