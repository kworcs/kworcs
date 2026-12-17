from dataclasses import dataclass

from kworcs.application.Events.publishers.RecentKnowledgebaseDocumentsChangedPublisher import \
    RecentKnowledgebaseDocumentsChangedPublisher
from kworcs.domain.use_cases.obsidian.UC_KB_OpenSpecifiedDocument import UC_KB_OpenSpecifiedDocument


@dataclass
class KB_UC__RecentDocumentsMenu__OpenSpecifiedDocument_04:
    uc_kb_open_document: UC_KB_OpenSpecifiedDocument
    publisher: RecentKnowledgebaseDocumentsChangedPublisher

    def execute(self, knowledgebase_folder_id: int, document_id: int):
        self.uc_kb_open_document.execute(knowledgebase_folder_id, document_id)
        self.publisher.publish()