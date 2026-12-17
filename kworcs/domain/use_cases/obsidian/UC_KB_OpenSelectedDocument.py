import logging
from dataclasses import dataclass

from kworcs.domain.stateful_services.SelectionManager import SelectionManager
from kworcs.domain.use_cases.obsidian.UC_KB_OpenSpecifiedDocument import UC_KB_OpenSpecifiedDocument

# Does anything open a document without selecting it in the GUI? Yes: recently used items menu
@dataclass
class UC_KB_OpenSelectedDocument:
    selection_mgr: SelectionManager
    uc_kb_openspecifieddocument: UC_KB_OpenSpecifiedDocument

    def __post_init__(self):
        self.logger = logging.getLogger(__name__)

    def execute(self):
        knowledgebase_folder_id = self.selection_mgr.get_selected_knowledgebase_folder()
        document_id = self.selection_mgr.get_selected_knowledgebase_document(knowledgebase_folder_id)
        self.logger.debug(f"knowledgebase_folder_id: {knowledgebase_folder_id} document_id: {document_id}")

        self.uc_kb_openspecifieddocument.execute(knowledgebase_folder_id, document_id)