from dataclasses import dataclass

from kworcs.infrastructure.database.repositories.DomainRepo import (
    DomainRepo,
)
from kworcs.infrastructure.database.repositories.TaskRepo import (
    TaskRepo,
)


# ======================================================================
# TASK READ MODEL
# ======================================================================

@dataclass
class TaskNode:
    id: int
    name: str
    parent_id: int | None
    domain_id: int | None
    completed_at_ms: int | None
    children: list["TaskNode"]
    is_collapsed: bool


@dataclass
class RenderTaskNode:
    id: int
    name: str
    parent_id: int | None
    domain_id: int | None
    children: list["RenderTaskNode"]
    is_match: bool
    has_match_in_sub_hierarchy: bool
    is_collapsed: bool

# ======================================================================
# CONCEPT READ MODEL
# ======================================================================

@dataclass
class KnowledgebaseFolderNode:
    id: int
    name: str
    parent_id: int | None
    domain_id: int | None
    children: list["KnowledgebaseFolderNode"]
    is_collapsed: bool


@dataclass
class RenderKnowledgebaseFolderNode:
    id: int
    name: str
    parent_id: int | None
    domain_id: int | None
    children: list["RenderKnowledgebaseFolderNode"]
    is_match: bool
    has_match_in_sub_hierarchy: bool
    is_collapsed: bool

# ======================================================================
# PROJECTION READ MODEL
# ======================================================================

@dataclass
class DomainNode:
    id: int
    name: str
    parent_id: int | None
    children: list["DomainNode"]
    is_collapsed: bool


@dataclass
class RenderDomainNode:
    id: int
    name: str
    parent_id: int | None
    children: list["RenderDomainNode"]
    is_match: bool
    has_match_in_sub_hierarchy: bool
    is_collapsed: bool


# ======================================================================
# TASK FILTER
# ======================================================================

def make_task_filter(domain_id: str, show_completed_tasks : bool):

    return lambda node: (
            node.domain_id == domain_id
            and ( node.completed_at_ms is None or show_completed_tasks )
    )

    # truth table
    # A = node.completed_at_ms is None = Not Completed
    # B = show_completed_tasks (SCT)
    # Required = show if not completed (A) or show_completed_tasks (B)
    # Solution = A or B
    # A B  Req     Solution
    # 0 0  0       0
    # 0 1  1       1
    # 1 0  1       1
    # 1 1  1       1

# ======================================================================
# KB FILTER
# ======================================================================

# def make_knowledgebase_folder_filter(domain_id: str):
#     return lambda node: (
#         node.domain_id == domain_id
#     )


# ======================================================================
# READ MODEL SERVICE
# ======================================================================

@dataclass
class ReadModelService:

    task_repo: TaskRepo
    projections_repo: DomainRepo

    # ==================================================================
    # TASKS
    # ==================================================================

    def get_projected_task_hierarchy(
        self,
        domain_id: int | None = None,
        show_completed_tasks: bool = False
    ) -> list[RenderTaskNode] | None:
        if domain_id is None: return
        roots = self._build_task_forest()
        filter_fn = make_task_filter(domain_id, show_completed_tasks)
        projected_roots = []
        for root in roots:
            projected = self._project_task(root, filter_fn)
            if projected is not None:
                projected_roots.append(projected)
        if not projected_roots:
            return None
        return projected_roots

    # ==================================================================
    # KNOWLEDGEBASE
    # ==================================================================

    def get_projected_knowledgebase_folder_hierarchy(self) -> list[RenderTaskNode] | None:
        roots = self._build_knowledgebase_forest()
        #filter_fn = make_knowledgebase_folder_filter()
        projected_roots = []
        for root in roots:
            projected_roots.append(root)
        if not projected_roots:
            return None
        return projected_roots

    # ==================================================================
    # DOMAINS
    # ==================================================================

    def get_domain_hierarchy(
        self,
    ) -> list[RenderDomainNode] | None:
        roots = self._build_projection_forest()
        projected_roots = []
        for root in roots:
            projected = self._project_projection(root, lambda node: True)
            if projected is not None:
                projected_roots.append(projected)
        if not projected_roots:
            return None
        return projected_roots

    # ==================================================================
    # TASK FOREST
    # ==================================================================

    def _build_task_forest(self) -> list[TaskNode]:

        rows = self.task_repo.db_connection.connection.execute(
            "SELECT * FROM tasks"
        ).fetchall()

        tasks = {
            row["id"]: TaskNode(
                id=row["id"],
                name=row["name"],
                parent_id=row["parent_id"],
                domain_id=row["projection_id"],
                completed_at_ms=row["completed_at_ms"],
                children=[],
                is_collapsed=row["is_collapsed"]
            )
            for row in rows
        }

        roots = []

        for task in tasks.values():

            if (
                task.parent_id is not None
                and task.parent_id in tasks
            ):
                tasks[task.parent_id].children.append(task)
            else:
                roots.append(task)

        return roots

    # ==================================================================
    # PROJECTION FOREST
    # ==================================================================

    def _build_projection_forest(self) -> list[DomainNode]:

        rows = self.projections_repo.db_connection.connection.execute(
            "SELECT * FROM projections"
        ).fetchall()

        projections = {
            row["id"]: DomainNode(
                id=row["id"],
                name=row["name"],
                parent_id=row["parent_id"],
                children=[],
                is_collapsed=row["is_collapsed"]
            )
            for row in rows
        }

        roots = []

        for projection in projections.values():

            if (
                projection.parent_id is not None
                and projection.parent_id in projections
            ):
                projections[
                    projection.parent_id
                ].children.append(projection)
            else:
                roots.append(projection)

        return roots

    # ==================================================================
    # KNOWLEDGEBASE FOREST
    # ==================================================================

    def _build_knowledgebase_forest(self) -> list[TaskNode]:

        rows = self.task_repo.db_connection.connection.execute(
            "SELECT * FROM knowledgebase_folders"
        ).fetchall()

        knowledgebase_folders = {
            row["id"]: KnowledgebaseFolderNode(
                id=row["id"],
                name=row["name"],
                parent_id=row["parent_id"],
                domain_id=row["projection_id"],
                #completed_at_ms=row["completed_at_ms"],
                children=[],
                is_collapsed=row["is_collapsed"]
            )
            for row in rows
        }

        roots = []

        for knowledgebase_folder in knowledgebase_folders.values():

            if (
                    knowledgebase_folder.parent_id is not None
                    and knowledgebase_folder.parent_id in knowledgebase_folders
            ):
                knowledgebase_folders[knowledgebase_folder.parent_id].children.append(knowledgebase_folder)
            else:
                roots.append(knowledgebase_folder)

        return roots

    # ==================================================================
    # TASK PROJECTOR
    # ==================================================================

    def _project_task(
        self,
        node: TaskNode,
        filter_fn,
    ) -> RenderTaskNode | None:

        children = []
        has_match = False

        for child in node.children:

            projected = self._project_task(
                child,
                filter_fn,
            )

            if projected is not None:
                children.append(projected)

                has_match = (
                    has_match
                    or projected.has_match_in_sub_hierarchy
                )

        is_match = filter_fn(node)

        if not is_match and not has_match:
            return None

        return RenderTaskNode(
            id=node.id,
            name=node.name,
            parent_id=node.parent_id,
            domain_id=node.domain_id,
            children=children,
            is_match=is_match,
            has_match_in_sub_hierarchy=(
                is_match or has_match
            ),
            is_collapsed=node.is_collapsed
        )

    # ==================================================================
    # PROJECTION PROJECTOR
    # ==================================================================

    def _project_projection(
        self,
        node: DomainNode,
        filter_fn,
    ) -> RenderDomainNode | None:

        children = []
        has_match = False

        for child in node.children:

            projected = self._project_projection(
                child,
                filter_fn,
            )

            if projected is not None:
                children.append(projected)

                has_match = (
                    has_match
                    or projected.has_match_in_sub_hierarchy
                )

        is_match = filter_fn(node)

        if not is_match and not has_match:
            return None

        return RenderDomainNode(
            id=node.id,
            name=node.name,
            parent_id=node.parent_id,
            children=children,
            is_match=is_match,
            has_match_in_sub_hierarchy=(
                is_match or has_match
            ),
            is_collapsed=node.is_collapsed
        )
