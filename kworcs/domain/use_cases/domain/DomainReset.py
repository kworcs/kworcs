from dataclasses import dataclass

from kworcs.application.Events.publishers.DomainHierarchyChangedPublisher import DomainHierarchyChangedPublisher
from kworcs.application.Events.publishers.TaskHierarchyChangedPublisher import TaskHierarchyChangedPublisher
from kworcs.domain.stateless_services.Obsidian.VaultPathService import VaultPathService
from kworcs.domain.stateless_services.Vault.transform_vault_roots.VaultDomainTransform import VaultDomainTransform
from kworcs.infrastructure.database.repositories.DomainRepo import DomainRepo
from kworcs.infrastructure.database.repositories.TaskRepo import TaskRepo


@dataclass(frozen=True)
class DomainReset:
    domain_repo: DomainRepo
    task_repo: TaskRepo
    vault_transform_domain: VaultDomainTransform
    vault_path_service: VaultPathService
    domain_hierarchy_changed_publisher: DomainHierarchyChangedPublisher
    task_hierarchy_changed_publisher: TaskHierarchyChangedPublisher

    def execute(self):
        root_domain_ids = self.domain_repo.get_root_ids()
        new_domain_id = self.domain_repo.add_domain(name="New Domain", parent_id=None)
        for domain_id in root_domain_ids:
            self._demote_domain_to_task(domain_id, new_domain_id, parent_task_id=None)
        old_domain_ids = self.domain_repo.get_ids_except(new_domain_id)
        self.domain_repo.delete_records_by_id(old_domain_ids)
        self.domain_hierarchy_changed_publisher.publish()
        self.task_hierarchy_changed_publisher.publish()

    def _demote_domain_to_task(self, domain_id, new_domain_id, parent_task_id):
        domain_name = self.domain_repo.get_domain_name(domain_id)
        task_id = self.task_repo.add_task(domain_name, parent_task_id, new_domain_id)
        orig_domain_nodepath = self.domain_repo.get_node_path(domain_id, join_str="/")
        new_task_nodepath =  self.vault_path_service.task_logicalpath(new_domain_id, task_id)
        self.task_repo.move_domain_tasks(domain_id, new_domain_id, task_id)
        self.task_repo.set_domain_id_for_domain(domain_id, new_domain_id)
        self.vault_transform_domain.execute(orig_domain_nodepath, new_task_nodepath)
        child_domain_ids = self.domain_repo.get_child_ids(domain_id)
        for child_domain_id in child_domain_ids:
            self._demote_domain_to_task(child_domain_id, new_domain_id, task_id)
