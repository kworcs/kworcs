import pytest
from test.scenario import Scenario


class TestImportTextAsNewRootTasks:
    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        text = """
root1
    1a
        1ai
        1aii
    1b
        1bi
        1bii    
"""
        request.cls.s = (
            Scenario()
            # ARRANGE
            .with_test_app().disable_system_services()
            # ACT
            .import_text_as_new_root(text)
        )
        yield

    def test_task_count(self): 
        assert self.s.get_task_count() == 7

    def test_parent_ids(self):
        root1_id = self.s.get_task_id_from_task_name("root1")
        _1a_id = self.s.get_task_id_from_task_name("1a")
        _1ai_id = self.s.get_task_id_from_task_name("1ai")
        _1aii_id = self.s.get_task_id_from_task_name("1aii")
        _1b_id = self.s.get_task_id_from_task_name("1b")
        _1bi_id = self.s.get_task_id_from_task_name("1bi")
        _1bii_id = self.s.get_task_id_from_task_name("1bii")
        self.s.assert_parent_id(_1a_id, root1_id)
        self.s.assert_parent_id(_1ai_id, _1a_id)
        self.s.assert_parent_id(_1aii_id, _1a_id)
        self.s.assert_parent_id(_1b_id, root1_id)
        self.s.assert_parent_id(_1bi_id, _1b_id)
        self.s.assert_parent_id(_1bii_id, _1b_id)
