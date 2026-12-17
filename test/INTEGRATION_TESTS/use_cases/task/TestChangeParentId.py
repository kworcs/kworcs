import pytest
from test.scenario import Scenario

# this test also needs to start the tasks in order for obsidian folders to exist
# but first, this is perhaps a good way to debug that it is attempting to move non existing folders.
class TestChangeParentId:
    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        request.cls.s = (
            Scenario()
            # ARRANGE
            .with_test_app().disable_system_services()
            .assert_task_count(0)
            .add_test_domain()
            .add_task("task a", None, 1).assert_task_count(1).assert_task_id("task a", 1)
            .add_task("task b", None, 1).assert_task_count(2).assert_task_id("task b", 2)
            .add_task("subtask", 1, 1).assert_task_count(3).assert_task_id("subtask", 3)
            .assert_parent_id(3, 1)
            .select_task_id(1)
            .start_selected_timebox()
            .select_task_id(2).start_selected_timebox()
            .select_task_id(3).start_selected_timebox()
            .end_timebox()
            # ACT
            .change_task_parent_id([3], 2)
        )
        yield
    def test_parent_id(self): 
        assert self.s.assert_parent_id(3, 2)
