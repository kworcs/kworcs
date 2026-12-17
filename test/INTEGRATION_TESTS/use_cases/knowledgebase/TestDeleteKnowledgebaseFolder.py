import pytest

from test.scenario import Scenario


# =============================================================
# INITIAL KNOWLEDGE_ELEMENT STRUCTURE
#
# knowledgebase_folder: a
# ├── knowledgebase_folder: a1
# └── knowledgebase_folder: a2
#
# ACTION: delete knowledgebase_folder A
#
# RESULT
#
# knowledgebase_folder: a1
# knowledgebase_folder: a2
# =============================================================

class TestDeleteKnowledgebaseFolder:

    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        request.cls.s = (
            Scenario()
            .with_test_app()
            .disable_system_services()
            .create_knowledgebase_folder_A_A1_A2()
        )
        yield

    def test_initial_domain_count(self):
        self.s.assert_domain_count(0)

    def test_initial_domain_knowledge_count(self):
        self.s.assert_knowledgebase_folder_count(3)

    def test_inital_knowledgebase_folder_document_a_not_exists(self):
        assert not self.s.vault_file_exists(
            "Knowledgebase/a/Reference.md"
        )

    def test_inital_knowledgebase_folder_document_a1_exists(self):
        assert self.s.vault_file_exists(
            "Knowledgebase/a/a1/Reference.md"
        )

    def test_inital_knowledgebase_folder_document_a2_exists(self):
        assert self.s.vault_file_exists(
            "Knowledgebase/a/a2/Reference.md"
        )

    # ACT
    def test_delete_knowledgebase_folder(self):
        self.s.delete_knowledgebase_folder(self.s.ctx.a_id)

    def test_knowledgebase_folder_count_after_deletion(self):
        self.s.assert_knowledgebase_folder_count(2)

    @pytest.mark.parametrize(
        "knowledgebase_folder_name, expected_parent_name",
        [
            ("a1", None),
            ("a2", None),
        ]
    )
    def test_knowledgebase_folder_domain_ids_parents(self, knowledgebase_folder_name, expected_parent_name):
        self.s.assert_knowledgebase_folder_parent_id(
            knowledgebase_folder_id=self.s.app_query.get_knowledgebase_folder_id_from_name(knowledgebase_folder_name),
            expected_knowledgebase_folder_parent_id=self.s.app_query.get_knowledgebase_folder_id_from_name(expected_parent_name)
        )

    def test_after_delete_knowledgebase_folder_document_a1_remove(self):
        assert not self.s.vault_file_exists(
            "Knowledgebase/a/a1/Reference.md"
        )
    def test_after_delete_knowledgebase_folder_document_a2_remove(self):
        assert not self.s.vault_file_exists(
            "Knowledgebase/a/a2/Reference.md"
        )
    def test_knowledgebase_folder_documents_moved_a1(self):
        assert self.s.vault_file_exists(
            "Knowledgebase/a1/Reference.md"
        )

    def test_knowledgebase_folder_documents_moved_a2(self):
        assert self.s.vault_file_exists(
            "Knowledgebase/a2/Reference.md"
        )
