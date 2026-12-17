import pytest
from test.scenario import Scenario

class TestChangeKnowledgebaseFolderParentId:
    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        request.cls.s = (
            Scenario()
            # ARRANGE
            .with_test_app().disable_system_services()
            .assert_knowledgebase_folder_count(0)
            .add_test_domain()

            .add_knowledgebase_folder("knowledgebase_folder a", None)
            .assert_knowledgebase_folder_count(1)
            .assert_knowledgebase_folder_id("knowledgebase_folder a", 1)

            .add_knowledgebase_folder("knowledgebase_folder b", None)
            .assert_knowledgebase_folder_count(2)
            .assert_knowledgebase_folder_id("knowledgebase_folder b", 2)

            .add_knowledgebase_folder("subknowledgebase_folder", 1)
            .assert_knowledgebase_folder_count(3)
            .assert_knowledgebase_folder_id("subknowledgebase_folder", 3)

            .assert_knowledgebase_folder_parent_id(3, 1)
            .select_knowledgebase_folder_id(1)

            # ACT
            .set_knowledgebase_folder_parent_id([3], 2)
        )
        yield
    def test_parent_id(self): 
        assert self.s.assert_knowledgebase_folder_parent_id(3, 2)
