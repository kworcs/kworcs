from dataclasses import dataclass

from kworcs.domain.stateless_services.Obsidian.ObsidianMoveTaskDirService import ObsidianMoveTaskDirService
from kworcs.domain.stateless_services.Obsidian.VaultPathService import VaultPathService
from kworcs.domain.stateless_services.DocumentManagement.VaultFilesystemService import VaultFilesystemService
from kworcs.infrastructure.database.repositories.TaskRepo import TaskRepo


@dataclass
class SetDomainOnTaskHierarchyAndRemoveRoot:

    task_repo: TaskRepo
    vault_path_service: VaultPathService
    obsidian_move_task_dir_service: ObsidianMoveTaskDirService
    fs_service : VaultFilesystemService

    def execute(self, task_id, new_domain_id):

        parent_task_id = self.task_repo.get_parent_id(task_id)

        for child_id in self.task_repo.get_child_ids(task_id):
            orig_domain_id = self.task_repo.get_scalar_where_id("projection_id", child_id)
            orig_document_dir = self.vault_path_service.task_vaultpath(orig_domain_id, child_id)

            self.task_repo.set_node_parent(child_id, parent_task_id)
            # this sets the task parent_id to none, making it a root element in the specified domain
            self.task_repo.set_domain_on_task_hierarchy(
                child_id,
                new_domain_id
            )

            # Move the vault document dir to its new logical location
            new_document_dir = self.vault_path_service.task_vaultpath(new_domain_id, child_id)
    #new_document_dir = new_document_dir.parent # remove the leaf folder, since the task no longer exists
            self.obsidian_move_task_dir_service.execute(orig_document_dir, new_document_dir)

        self.task_repo.delete_task(task_id)

        self.fs_service.remove_empty_directories()