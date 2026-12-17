from dataclasses import dataclass

from kworcs.application.Events.publishers.TaskHierarchyChangedPublisher import TaskHierarchyChangedPublisher
from kworcs.domain.stateless_services.Obsidian.VaultPathService import VaultPathService
from kworcs.domain.stateless_services.DocumentManagement.VaultFilesystemService import VaultFilesystemService
from kworcs.domain.stateless_services.Vault.transform_vault_roots.VaultTaskTransform import VaultTaskTransform
from kworcs.infrastructure.database.repositories.TaskRepo import TaskRepo


@dataclass
class SetDomainOnTaskHierarchy:
    task_repo: TaskRepo
    vault_path_service: VaultPathService
    vault_task_transform: VaultTaskTransform
    fs_service : VaultFilesystemService
    task_hierarchy_changed_publisher: TaskHierarchyChangedPublisher

    def execute(self, task_id, new_domain_id):
        orig_domain_id = self.task_repo.get_scalar_where_id("projection_id", task_id)
        orig_document_dir = self.vault_path_service.task_logicalpath(orig_domain_id, task_id)
        # this sets the task parent_id to none, making it a root element in the specified domain
        self.task_repo.set_domain_on_task_hierarchy(task_id, new_domain_id)
        # Move the vault document dir to its new logical location
        new_document_dir = self.vault_path_service.task_logicalpath(new_domain_id, task_id)
        self.vault_task_transform.execute(orig_document_dir, new_document_dir)
        self.fs_service.remove_empty_directories()
        self.task_hierarchy_changed_publisher.publish()