from dataclasses import dataclass

from kworcs.domain.use_cases.obsidian.AddTaskWikiLink import AddTaskWikiLink


@dataclass(frozen=True)
class SimpleAddTaskWikiLink:
    add_task_wiki_link : AddTaskWikiLink

    def execute(
        self,
        document_domain_id,
        document_task_id,
        referenced_domain_id,
        referenced_task_id
    ):
        self.add_task_wiki_link.execute(
            document_domain_id=document_domain_id,
            document_task_id=document_task_id,
            document_filename="Workbook.md",
            referenced_domain_id=referenced_domain_id,
            referenced_task_id=referenced_task_id,
            reference_filename="Workbook.md",
            text_before_reference="\nSee ",
            text_after_reference=".\n"
        )