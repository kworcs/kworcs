from dataclasses import dataclass

from kworcs.application.Events.publishers.DomainHierarchyChangedPublisher import DomainHierarchyChangedPublisher
from kworcs.application.Events.publishers.TaskHierarchyChangedPublisher import TaskHierarchyChangedPublisher
from kworcs.application.Exceptions.Exceptions import ValidationError
from kworcs.domain.stateless_services.Obsidian.ObsidianMoveTaskDirService import ObsidianMoveTaskDirService
from kworcs.domain.stateless_services.Obsidian.VaultPathService import VaultPathService
from kworcs.domain.use_case_facades.AppQuery import AppQuery
from kworcs.domain.use_cases.domain.AddDomain import AddDomain
from kworcs.domain.use_cases.domain.DeleteDomain import DeleteDomain
from kworcs.domain.use_cases.domain.SetDomainOnTaskHierarchyAndRemoveRoot import SetDomainOnTaskHierarchyAndRemoveRoot
from kworcs.infrastructure.database.repositories.DomainRepo import DomainRepo
from kworcs.infrastructure.database.repositories.TaskRepo import TaskRepo


@dataclass(frozen=True)
class DissolveDomain:
    task_repo: TaskRepo
    domain_repo : DomainRepo
    vault_path_service: VaultPathService
    obsidian_move_task_dir_service : ObsidianMoveTaskDirService
    app_query : AppQuery
    add_domain : AddDomain
    set_domain_on_task_hierarchy_and_remove_root : SetDomainOnTaskHierarchyAndRemoveRoot
    delete_domain : DeleteDomain
    domain_hierarchy_changed_publisher: DomainHierarchyChangedPublisher
    task_hierarchy_changed_publisher: TaskHierarchyChangedPublisher

    def execute(self, domain_id):
        self.validate_domain_dissolveable(domain_id)
        domain_name = self.app_query.get_domain_name(domain_id)
        parent_domain_id = self.domain_repo.get_parent_id(domain_id)
        parent_domain_name = self.app_query.get_domain_name(parent_domain_id) if parent_domain_id is not None else None
        root_tasks = self.task_repo.get_all_root_level_tasks_where_domain(domain_id)
        for task_id in root_tasks:
            task_name = self.app_query.get_task_name(task_id)
            new_domain_name = task_name
            self.add_domain.execute(parent_domain_id, new_domain_name)
            new_domain_id = self.app_query.get_domain_id_from_name(new_domain_name)
            assert self.domain_repo.get_parent_id(new_domain_id) == parent_domain_id
            self.set_domain_on_task_hierarchy_and_remove_root.execute(task_id, new_domain_id)
        self.delete_domain.execute(domain_id)
        self.domain_hierarchy_changed_publisher.publish()
        self.task_hierarchy_changed_publisher.publish()

    def validate_domain_dissolveable(self, domain_id):
        root_tasks = self.task_repo.get_all_root_level_tasks_where_domain(domain_id)
        for task_id in root_tasks:
            task_name = self.app_query.get_task_name(task_id)
            if self.app_query.task_has_timeboxes(task_id):
                raise ValidationError(f"Task {task_name} ({task_id}) cannot be promoted to domain since it has associated timeboxes")

            if self.app_query.task_has_documents(task_id):
                raise ValidationError(
                    f"Task {task_name} ({task_id}) cannot be promoted to domain "
                    "since it has associated documents"
                )