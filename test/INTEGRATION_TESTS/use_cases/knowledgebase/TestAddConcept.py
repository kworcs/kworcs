import pytest
from test.scenario import Scenario

class TestAddKnowledgebaseFolder:
    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        request.cls.s = (
            Scenario()
            # ARRANGE
            .with_test_app().disable_system_services()
            .assert_knowledgebase_folder_count(0)
            # ACT
            .add_knowledgebase_folder("knowledgebase_folder a", None)
        )
        yield
    def test_knowledgebase_folder_count(self): self.s.assert_knowledgebase_folder_count(1)
