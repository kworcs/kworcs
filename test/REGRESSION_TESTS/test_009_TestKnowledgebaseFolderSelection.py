import pytest
from test.scenario import Scenario

# Regression: getting the selected folder does not reflect the most recent set

class TestKnowledgebaseFolderSelection:
    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        request.cls.s = (
            Scenario()
            # ARRANGE
            .with_test_app().disable_system_services()
            .assert_knowledgebase_folder_count(0)
            # ACT
            .add_knowledgebase_folder("A", parent_id=None)
            .assert_knowledgebase_folder_id(name="A", value=1)
            .add_knowledgebase_folder("B", parent_id=1)
            .assert_knowledgebase_folder_id(name="B", value=2)
            .add_knowledgebase_folder("C", parent_id=2)
            .assert_knowledgebase_folder_id(name="C", value=3)
            .uc_kb_set_selected_folder(1)
            .uc_kb_set_selected_folder(2)
            .uc_kb_set_selected_folder(3)
        )
        yield
    def test_knowledgebase_folder_count(self): self.s.assert_knowledgebase_folder_count(3)
    def test_currently_selected_kb_folder(self): self.s.assert_selected_kb_folder(3)
    def test_previously_selected_kb_folder(self): self.s.assert_previously_selected_kb_folder(2)
