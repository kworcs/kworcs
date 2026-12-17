from dataclasses import dataclass

from kworcs.application.Events.publishers.TaskSelectionChangedPublisher import TaskSelectionChangedPublisher
from kworcs.domain.stateful_services.SelectionManager import SelectionManager
from kworcs.infrastructure.database.repositories.AppStateRepo import AppStateRepo
from kworcs.domain.stateless_services.Obsidian.VaultPathService import VaultPathService


@dataclass(frozen=True)
class SetSelectedTask:
    selection_manager : SelectionManager
    task_selection_changed_publisher: TaskSelectionChangedPublisher
    app_state_repo : AppStateRepo
    vault_path_service: VaultPathService

    def execute(self, task_id, domain_id):
        nodepath = self.vault_path_service.task_logicalpath(domain_id, task_id)
        self.app_state_repo.set_selected_domain_id(domain_id)
        changed = self.selection_manager.set_selected_task(
            task_id, domain_id, nodepath
        )

        #if changed:
        self.task_selection_changed_publisher.publish(task_id)
