from dataclasses import dataclass
from kworcs.domain.stateful_services.SelectionManager import SelectionManager


@dataclass(frozen=True)
class UC_KB_SetSelectedKnowledgebaseDocument:
    selection_mgr : SelectionManager

    def execute(self, knowledgebase_folder_id : int, document_id : int):
        if knowledgebase_folder_id is None:
            raise ValueError("knowledgebase_folder_id is None")
        if document_id is None:
            raise ValueError("document_id is None")
        self.selection_mgr.set_selected_knowledgebase_document(knowledgebase_folder_id, document_id)

        # no need to publish anything since the gui already is up to date since it created the selection, and nothing else in the gui depends on it (eventually you might have some document properties that need updating)