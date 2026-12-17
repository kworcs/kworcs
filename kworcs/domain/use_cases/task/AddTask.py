from dataclasses import dataclass
from kworcs.application.Events.publishers.TaskHierarchyChangedPublisher import TaskHierarchyChangedPublisher
from kworcs.domain.stateless_services.Obsidian.VaultPathService import VaultPathService
from kworcs.domain.stateless_services.DocumentManagement.VaultFilesystemService import VaultFilesystemService
from kworcs.infrastructure.database.repositories.TaskRepo import TaskRepo


@dataclass(frozen=True)
class AddTask:
    task_hierarchy_changed_publisher : TaskHierarchyChangedPublisher
    task_repo : TaskRepo
    vault_path_service : VaultPathService
    filesystem_service : VaultFilesystemService

    def execute(
            self,
            task_name : str,
            parent_id : int,
            domain_id : int
    ):
        task_id = self.task_repo.add_task(task_name, parent_id, domain_id)
        document_dir = self.vault_path_service.task_fspath(domain_id, task_id)
        self.filesystem_service.create_directory(document_dir)
        self.task_hierarchy_changed_publisher.publish()