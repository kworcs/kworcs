import pytest
from test.scenario import Scenario

# =============================================================
# INITIAL TASK STRUCTURE
#
# D1
# └── C1
#     ├── C1a
#     └── C1b
#
# ACTION: delete knowledgebase_folder A
#
# RESULT
#
# D1
# └── C1
#     ├── C1a
#     └── C1b-RENAMED

# =============================================================
class TestRenameKnowledgebaseFolder:
    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        request.cls.s = (
            Scenario()
            # ARRANGE
            .with_test_app().disable_system_services()
            .add_knowledgebase_folder_simple()
            .create_C1ab_documents()
            .add_C1ab_test_wikilinks()
            .assert_knowledgebase_folder_count(3)
            .assert_knowledgebase_folder_id("C1b", 3)
            .set_selected_domain(1)
            .select_knowledgebase_folder_id(3)
            .reset_events_called()
            # ACT
            .rename_knowledgebase_folder(3, "C1b-RENAMED")
        )
        yield

    def test_knowledgebase_folder_name(self):
        assert self.s.get_knowledgebase_folder_name(3) == "C1b-RENAMED"

    def test_C1a_exists(self):
        assert self.s.vault_file_exists(
            "Knowledgebase/C1/C1a/Reference.md"
        )

    def test_orig_C1b_moved(self):
        assert not self.s.vault_file_exists(
            "Knowledgebase/C1/C1b/Reference.md"
        )

    def test_C1b(self):
        assert self.s.vault_file_exists(
            "Knowledgebase/C1/C1b-RENAMED/Reference.md"
        )

    def test_orig_contents_no_longer_exists(self):
        content = self.s.read_vault_file(
            "Knowledgebase/C1/C1a/Reference.md"
        )
        assert not "[[Knowledgebase/C1/C1b/Reference.md" in content

    def test_wikilinks_updated(self):
        content = self.s.read_vault_file(
            "Knowledgebase/C1/C1a/Reference.md"
        )
        assert "[[Knowledgebase/C1/C1b-RENAMED/Reference.md" in content

