from dataclasses import dataclass

from kworcs.domain.use_case_facades.AppQuery import AppQuery
from kworcs.domain.use_cases.obsidian.AppendToFile import AppendToFile


@dataclass(frozen=True)
class AddTaskWikiLink:
    app_query: AppQuery
    append_to_file : AppendToFile


    def execute(
            self,
            document_domain_id,
            document_task_id,
            document_filename,
            referenced_domain_id,
            referenced_task_id,
            reference_filename,
            text_before_reference,
            text_after_reference
    ):
        document_append_dir = self.app_query.vault_path_service.task_fspath(
            domain_id=document_domain_id,
            task_id=document_task_id
        )

        referenced_document_dir = self.app_query.vault_path_service.task_vaultpath(
            domain_id=referenced_domain_id,
            task_id=referenced_task_id
        )

        document_reference_file = referenced_document_dir / reference_filename
        document_append_file = document_append_dir / document_filename

        self.append_to_file.execute(
            filepath=document_append_file,
            text=f"{text_before_reference}[[{document_reference_file}]]{text_after_reference}"
        )
        return self