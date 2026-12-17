from dataclasses import dataclass

@dataclass(frozen=True)
class KnowledgebaseFolderSelectionChanged:
    knowledgebase_folder_id : int
