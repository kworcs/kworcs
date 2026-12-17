from kworcs.infrastructure.database.repositories.TaskRepo import TaskRepo


class TabIndentedTasksOutlineImporter:

    @classmethod
    def parse_tasks_text_to_tasks(cls, text: str, task_repo : TaskRepo, domain_id, parent_id : int | None = None):
        """
        Import a tab-indented task outline.

        Rules:
        - Tabs define hierarchy (spaces forbidden)
        - Depth 0 = Project
        - Depth >=1 = Objective
        - Depth may only increase by 1 at a time
        """
        text = text.replace('    ', '\t')

        stack = {}  # depth -> node
        prev_depth = 0

        for lineno, raw_line in enumerate(text.splitlines(), start=1):
            if not raw_line.strip():
                continue  # ignore empty lines

            if raw_line.startswith(" "):
                raise ValueError(f"Line {lineno}: spaces used for indentation (tabs only)")

            #depth = raw_line.count("\t")

            # Count only leading tabs
            depth = 0
            for char in raw_line:
                if char == "\t":
                    depth += 1
                else:
                    break

            name = raw_line.lstrip("\t").strip()

            if not name:
                raise ValueError(f"Line {lineno}: empty node name")

            if depth > prev_depth + 1:
                raise ValueError(
                    f"Line {lineno}: invalid indentation jump "
                    f"(from {prev_depth} to {depth})"
                )

            if depth == 0:

                # fix to allow a parent to be specified
                # node = task_repo.add_task(name, parent_id, None)

                node = task_repo.add_task(name, parent_id, domain_id)
            else:
                parent = stack.get(depth - 1)
                if parent is None:
                    raise ValueError(
                        f"Line {lineno}: no parent at depth {depth - 1}"
                    )
                node = task_repo.add_task(name, parent, domain_id)

            stack[depth] = node

            # prune deeper stack entries
            for d in list(stack.keys()):
                if d > depth:
                    del stack[d]

            prev_depth = depth
