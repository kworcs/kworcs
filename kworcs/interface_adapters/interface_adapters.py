from kworcs.application.Events.publishers.TaskSelectionChangedPublisher import TaskSelectionChangedPublisher
from kworcs.domain.stateless_services.Obsidian.ObsidianTaskDocumentLaunchService import ObsidianTaskDocumentLaunchService
from kworcs.domain.use_cases.fsm_dispatch.FsmDispatchStartSelectedTask import FsmDispatchStartSelectedTask
from kworcs.domain.use_cases.task.SetSelectedTask import SetSelectedTask
from kworcs.domain.fsm.TaskManagerFSMDispatcher import TaskManagerFSMDispatcher
from kworcs.domain.use_cases.knowledgebase.UC_KB_SetSelectedKnowledgebaseDocument import \
    UC_KB_SetSelectedKnowledgebaseDocument
from kworcs.domain.use_cases.knowledgebase.UC_KB_SetSelectedKnowledgebaseFolder import \
    UC_KB_SetSelectedKnowledgebaseFolder
from kworcs.domain.use_cases.obsidian.UC_KB_OpenSelectedDocument import UC_KB_OpenSelectedDocument
from kworcs.interface_adapters.use_cases import KB_UC__RecentDocumentsMenu__OpenSpecifiedDocument_04

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class InterfaceAdapter(ABC):
    @abstractmethod
    def controller(self): pass

# ---------------------------------------------------------------------------------------------------------------------
# TASK
# ---------------------------------------------------------------------------------------------------------------------

@dataclass
class TASK_CTL__TaskContextPanel_HamburgerMenu__StartTask_01(InterfaceAdapter):
    fms_dispatch_start_selected_task: FsmDispatchStartSelectedTask
    def controller(self): self.fms_dispatch_start_selected_task.execute()

@dataclass
class TASK_CTL__TaskContextPanel_OperationsButton__StartTask_02(InterfaceAdapter):
    fms_dispatch_start_selected_task: FsmDispatchStartSelectedTask
    def controller(self): self.fms_dispatch_start_selected_task.execute()


#####

@dataclass
class TASK_CTL__TaskContextPanel_DocumentsTab__OpenDocument_03(InterfaceAdapter):
    task_document_launch_service : ObsidianTaskDocumentLaunchService
    task_selection_changed_publisher: TaskSelectionChangedPublisher

    def controller(self, domain_id, task_id, create_if_not_exit):
        self.task_document_launch_service.execute(domain_id, task_id, create_if_not_exit)
        self.task_selection_changed_publisher.publish(task_id, domain_id)

@dataclass
class TASK_CTL__RecentTasksMenu__StartTask_04(InterfaceAdapter):
    set_selected_task: SetSelectedTask
    fsm_dispatch_start_selected_task : FsmDispatchStartSelectedTask
    def controller(self, domain_id: int, task_id: int) -> None:
        self.set_selected_task.execute(task_id, domain_id)
        self.fsm_dispatch_start_selected_task.execute()

@dataclass
class TASK_CTL__TreePanel_ContextMenu__StartTask_05(InterfaceAdapter):
    fsm_dispatcher: TaskManagerFSMDispatcher
    def controller(self): self.fsm_dispatcher.start_selected_timebox()

# ---------------------------------------------------------------------------------------------------------------------
# KB
# ---------------------------------------------------------------------------------------------------------------------

@dataclass
class KB_CTL__ContextPanel_DocumentsTab__OpenSelectedDocument_01(InterfaceAdapter):
    uc_kb_open_selected_document: UC_KB_OpenSelectedDocument
    def controller(self):
        self.uc_kb_open_selected_document.execute()

@dataclass
class KB_CTL__ContextPanel_DocumentsTab__SelectionChanged_02(InterfaceAdapter):
    uc_kb_set_selected_folder : UC_KB_SetSelectedKnowledgebaseFolder
    uc_kb_set_selected_document: UC_KB_SetSelectedKnowledgebaseDocument
    def controller(self, knowledgebase_folder_id, document_id):
        self.uc_kb_set_selected_folder.execute(knowledgebase_folder_id)
        self.uc_kb_set_selected_document.execute(knowledgebase_folder_id, document_id)

@dataclass
class KB_CTL__ContextPanel_DocumentsTab_DoubleClick__OpenSelectedDocument_03(InterfaceAdapter):
    uc_kb_set_selected_folder : UC_KB_SetSelectedKnowledgebaseFolder
    uc_kb_set_selected_document: UC_KB_SetSelectedKnowledgebaseDocument
    uc_kb_open_selected_document: UC_KB_OpenSelectedDocument

    def controller(self, knowledgebase_folder_id : int, document_id : int):
        self.uc_kb_set_selected_folder.execute(knowledgebase_folder_id)
        self.uc_kb_set_selected_document.execute(knowledgebase_folder_id, document_id)
        self.uc_kb_open_selected_document.execute()

@dataclass
class KB_CTL__RecentDocumentsMenu__OpenSpecifiedDocument_04(InterfaceAdapter):
    kb_uc__recentdocumentsmenu__openspecifieddocument_04: KB_UC__RecentDocumentsMenu__OpenSpecifiedDocument_04
    def controller(self, knowledgebase_folder_id: int, document_id: int):
        self.kb_uc__recentdocumentsmenu__openspecifieddocument_04.execute(knowledgebase_folder_id, document_id)
