from dataclasses import dataclass

from kworcs.application.Events.publishers.DomainHierarchyChangedPublisher import DomainHierarchyChangedPublisher
from kworcs.application.Events.publishers.TaskHierarchyChangedPublisher import TaskHierarchyChangedPublisher
from kworcs.application.Exceptions.Exceptions import ValidationError
from kworcs.domain.stateless_services.Obsidian.VaultPathService import VaultPathService
from kworcs.domain.stateless_services.DocumentManagement.VaultFilesystemService import VaultFilesystemService
from kworcs.domain.stateless_services.Vault.transform_vault_roots.VaultDomainTransform import VaultDomainTransform
from kworcs.domain.use_cases.domain.DeleteDomain import DeleteDomain
from kworcs.infrastructure.database.repositories.DomainRepo import DomainRepo
from kworcs.infrastructure.database.repositories.TaskRepo import TaskRepo


@dataclass(frozen=True)
class MergeDomain:
    task_repo: TaskRepo
    domain_repo: DomainRepo
    vault_path_service: VaultPathService
    vault_transform_domain_nodepath_service: VaultDomainTransform
    fs_service: VaultFilesystemService
    delete_domain: DeleteDomain
    domain_hierarchy_changed_publisher: DomainHierarchyChangedPublisher
    task_hierarchy_changed_publisher: TaskHierarchyChangedPublisher

    def validate_merge(
            self,
            selected_domain_id,
            target_domain_id,
    ):
        if selected_domain_id == target_domain_id:
            raise ValidationError(
                "Cannot merge a domain into itself"
            )

        if self.domain_repo.is_descendant(
                target_domain_id,
                selected_domain_id,
        ):
            raise ValidationError(
                "Cannot merge a domain into one of its descendants"
            )

    # Merge domain into another domain:
    # the selected domain name is used to create a new root task in the target domain
    # store the original vault path of the document_dir
    # the root tasks in the selected domain then have their domain_id set to the new domain_id
    # the new vault document_dr path is then obtained, and the document dir is moved
    # the selected domain is deleted
    def execute(self, selected_domain_id, target_domain_id):
        self.validate_merge(selected_domain_id, target_domain_id)
        selected_domain_name = self.domain_repo.get_domain_name(selected_domain_id)
        new_root_task_name = selected_domain_name
        new_root_task_id = self.task_repo.add_task(
            name=new_root_task_name,
            parent_id=None,
            domain_id=target_domain_id
        )

        for root_task_id in self.task_repo.get_all_root_level_tasks_where_domain(selected_domain_id):
            orig_domain_id = self.task_repo.get_scalar_where_id("projection_id", root_task_id)
            orig_document_dir = self.vault_path_service.task_vaultpath(orig_domain_id, root_task_id)

            self.task_repo.set_node_parent(root_task_id, new_root_task_id)
            # this sets the task parent_id to none, making it a root element in the specified domain
            self.task_repo.set_domain_on_task_hierarchy(
                root_task_id,
                target_domain_id
            )

            # Move the vault document dir to its new logical location
            new_document_dir = self.vault_path_service.task_vaultpath(target_domain_id, root_task_id)
            self.vault_transform_domain_nodepath_service.execute(orig_document_dir, new_document_dir)

        self.delete_domain.execute(selected_domain_id)
        self.fs_service.remove_empty_directories()

        self.domain_hierarchy_changed_publisher.publish()
        self.task_hierarchy_changed_publisher.publish()

