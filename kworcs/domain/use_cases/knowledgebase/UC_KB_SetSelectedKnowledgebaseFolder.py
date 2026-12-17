from dataclasses import dataclass

from kworcs.application.Events.publishers.KnowledgebaseSelectionChangedPublisher import KnowledgebaseSelectionChangedPublisher
from kworcs.domain.stateful_services.SelectionManager import SelectionManager
from kworcs.domain.use_cases.gui.SetSelectedDomain import SetSelectedDomain
from kworcs.infrastructure.database.repositories.AppStateRepo import AppStateRepo


@dataclass(frozen=True)
class UC_KB_SetSelectedKnowledgebaseFolder:
    task_selection_manager : SelectionManager
    knowledgebase_selection_changed_publisher: KnowledgebaseSelectionChangedPublisher
    set_persisted_domain : SetSelectedDomain
    app_state_repo : AppStateRepo

    def execute(self, knowledgebase_folder_id):
        changed = self.task_selection_manager.set_selected_knowledgebase_folder(knowledgebase_folder_id)
        if changed:
            self.knowledgebase_selection_changed_publisher.publish(knowledgebase_folder_id)
            # self.knowledgebase_folder_selection_changed_publisher.publish(knowledgebase_folder_id)