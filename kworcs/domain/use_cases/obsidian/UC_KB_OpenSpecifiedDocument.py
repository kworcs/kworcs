from dataclasses import dataclass

from kworcs.application.Events.publishers.RecentKnowledgebaseDocumentsChangedPublisher import \
    RecentKnowledgebaseDocumentsChangedPublisher
from kworcs.domain.stateless_services.DocumentManagement.KnowledgebaseDocumentCreationService import DocumentType
from kworcs.domain.stateless_services.DocumentManagement.MarkdownDocumentCreationAndAppendService import \
    MarkdownDocumentCreationAndAppendService
from kworcs.domain.stateless_services.Obsidian.ObsidianDocumentLaunchService import ObsidianDocumentLaunchService
from kworcs.domain.stateless_services.Obsidian.VaultPathService import VaultPathService
from kworcs.infrastructure.database.repositories.DocumentRepo import DocumentRepo
from kworcs.infrastructure.database.repositories.KnowledgebaseFolderRepo import KnowledgebaseFolderRepo

# Does anything open a document without selecting it in the GUI? Yes: recently used items menu

@dataclass(frozen=True)
class UC_KB_OpenSpecifiedDocument:
    document_repo : DocumentRepo
    obsidian_document_launch_service: ObsidianDocumentLaunchService
    recent_documents_changed: RecentKnowledgebaseDocumentsChangedPublisher
    markdown_document_creation_and_append_service: MarkdownDocumentCreationAndAppendService
    document_repo: DocumentRepo
    knowledgebase_folder_repo : KnowledgebaseFolderRepo
    vault_path_service : VaultPathService

    def execute(self, knowledgebase_folder_id, document_id):
        self.document_repo.set_last_opened_at_ms(document_id)
        filename = self.document_repo.get_filename(document_id)
        document_type = DocumentType.get_document_type(filename)
        folder_name = self.knowledgebase_folder_repo.get_name_from_id(knowledgebase_folder_id)
        document_path = self.vault_path_service.knowledgebase_document_fspath(knowledgebase_folder_id, document_id)
        if document_type == DocumentType.WORKBOOK:
            self.markdown_document_creation_and_append_service.create_or_append_workbook_file(document_path, folder_name)
        else:
            self.markdown_document_creation_and_append_service.create_reference_file(document_path, folder_name, is_knowledge_basedocument=True)
        self.obsidian_document_launch_service.execute_knowledgebase_document(
            knowledgebase_folder_id=knowledgebase_folder_id,
            document_id=document_id,
        )
        self.recent_documents_changed.publish()