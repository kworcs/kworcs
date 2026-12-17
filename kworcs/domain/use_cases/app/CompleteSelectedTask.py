from dataclasses import dataclass
from kworcs.domain.stateful_services.SelectionManager import SelectionManager
from kworcs.domain.use_cases.post_fsm.CompleteCurrentTask import CompleteCurrentTask
from kworcs.infrastructure.database.repositories.AppStateRepo import AppStateRepo

"""
@CONTRACT UC-007 CompleteSelectedTask
@USER_STORY
    A task is selected in the TasksDisplayPanel. The user presses the button "Complete selected task" on the TasksControlPanel. Independently of any other running task, the selected task is marked as completed. 
@GUARANTEES
   G001 Selected task is completed
   G002 Selected task documents are archived  
@PRE_CONDITIONS
    PRE001 A task is selected
@DELEGATES
    AS001 CompleteTaskApplicationService
    AS002 ArchiveTaskDocumentsApplicationService
@POST_CONDITIONS
    POST001 If the active task has been completed then stop the absence detection sevice 
"""

@dataclass(frozen=True)
class CompleteSelectedTask:
    task_selection_manager : SelectionManager
    app_state : AppStateRepo
    complete_current_task : CompleteCurrentTask

    def execute(self):
        domain_id = self.app_state.get_selected_domain_id()
        selected_task_id = self.task_selection_manager.get_selected_task(domain_id)
        if selected_task_id is None: raise RuntimeError("No selected task") # @implements(PC001)
        self.complete_current_task.execute(task_id=selected_task_id) # @implements(AS001, POST001)
