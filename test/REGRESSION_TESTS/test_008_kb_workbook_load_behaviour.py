import pytest
from pathlib import Path
from unittest.mock import create_autospec

from kworcs.domain.stateless_services.DocumentManagement.MarkdownDocumentCreationAndAppendService import MarkdownDocumentCreationAndAppendService
from kworcs.infrastructure.database.repositories.DocumentRepo import DocumentRepo
from kworcs.infrastructure.database.repositories.KnowledgebaseDocumentOwnershipRepo import \
    KnowledgebaseDocumentOwnershipRepo
from kworcs.infrastructure.database.repositories.KnowledgebaseFolderRepo import KnowledgebaseFolderRepo
from kworcs.domain.stateless_services.DocumentManagement.KnowledgebaseDocumentCreationService import KnowledgebaseDocumentCreationService

@pytest.fixture
def dependencies():
    markdown_service = create_autospec(MarkdownDocumentCreationAndAppendService, instance=True)
    knowledgebase_repo = create_autospec(KnowledgebaseFolderRepo, instance=True)
    document_repo = create_autospec(DocumentRepo, instance=True)
    knowledge_document_ownership_repo = create_autospec(KnowledgebaseDocumentOwnershipRepo, instance=True)
    knowledgebase_repo.get_name_from_id.return_value = "Development"
    knowledgebase_document_creation_service = KnowledgebaseDocumentCreationService(
        markdown_document_creation_and_append_service=markdown_service,
        knowledgebase_folder_repo=knowledgebase_repo,
        document_repo=document_repo,
        knowledge_document_ownership_repo=knowledge_document_ownership_repo
    )
    return knowledgebase_document_creation_service, markdown_service, knowledgebase_repo

@pytest.mark.parametrize(
    ("filename", "expected_method", "unexpected_method", "expected_kwargs"),
    [
        ("DevelopmentWorkbook.md",
         "create_or_append_workbook_file",
         "create_reference_file", {}),

        ("ProjectJournal.md",
         "create_or_append_workbook_file",
         "create_reference_file", {}),

        ("PersonalDiary.md",
         "create_or_append_workbook_file",
         "create_reference_file", {}),

        ("ApplicationLog.md",
         "create_or_append_workbook_file",
         "create_reference_file", {}),

        ("Architecture.md",
         "create_reference_file",
         "create_or_append_workbook_file",
         {"is_knowledge_basedocument": True}),

        ("DevelopmentPlan.md",
         "create_reference_file",
         "create_or_append_workbook_file",
         {"is_knowledge_basedocument": True}),
    ],
)
def test_execute_selects_correct_document_creation_method(dependencies, filename, expected_method, unexpected_method, expected_kwargs):
    knowledgebase_document_creation_service, markdown_service, knowledgebase_repo = dependencies
    document_path = Path("/tmp/Knowledgebase/Development") / filename
    folder_id = "folder-123"
    knowledgebase_document_creation_service.execute(knowledgebase_folder_id=folder_id, document_path=document_path)
    knowledgebase_repo.get_name_from_id.assert_called_once_with(folder_id)
    getattr(markdown_service, expected_method).assert_called_once_with(
        document_path,
        "Development",
        **expected_kwargs
    )
    getattr(markdown_service, unexpected_method).assert_not_called()