import pytest

from kworcs.application.Exceptions.Exceptions import ValidationError
from test.scenario import Scenario


# =============================================================
# INITIAL KNOWLEDGE_ELEMENT STRUCTURE
#
# knowledgebase_folder: a
# ├── Reference.md
# ├── knowledgebase_folder: a1
# └── knowledgebase_folder: a2
#
# ACTION: delete knowledgebase_folder A
#
# RESULT: raise exception: Task {knowledgebase_folder_id} cannot be deleted since it has associated files
#
# =============================================================

class TestDeleteKnowledgebaseFolder_existing_document:

    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        request.cls.s = (
            Scenario()
            .with_test_app()
            .disable_system_services()
            .create_knowledgebase_folder_domain_KE1_A_A1_A2__with_document_under_A()
        )
        yield

    def test_inital_knowledgebase_folder_document_a_exists(self):
        assert self.s.vault_file_exists(
            "Knowledgebase/a/Reference.md"
        )

    def test_delete_knowledgebase_folder_raises_validation_error(self):
        with pytest.raises(ValidationError):
            self.s.delete_knowledgebase_folder(
                self.s.ctx.a_id,
            )