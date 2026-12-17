import pytest

from test.scenario import Scenario



class TestKeepNewDocumentEdited:
    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        request.cls.s = (
            Scenario()
            # ARRANGE
            .with_test_app().disable_system_services()
            .with_6_tasks().select_task("task 1a")
            .create_task_workbook_document()
            .create_task_reference_document()
            .set_w_workbook("task 1a").set_w_reference("task 1a")
            .fsm_dispatch_start_selected_task()
            .set_x_workbook("task 1a").set_x_reference("task 1a")
            # ACT
            .append_workbook("task 1a", "abcdefghijklmnopqrstuvwxyz").append_reference("task 1a", "zyxwvutsrqponmlkjihgfedcba")
            .set_y_workbook("task 1a").set_y_reference("task 1a")
            .fsm_dispatch_end_timebox()
            .set_z_workbook("task 1a").set_z_reference("task 1a")
        )
        yield

    def test_workbook_exists(self): 
        assert self.s.workbook_exists("task 1a")
    def test_reference_exists(self): 
        assert self.s.reference_exists("task 1a")
    def test_workbook_state_x_persists(self):
        self.s.assert_workbook_state_is_y("task 1a")
        self.s.assert_workbook_state_is_z("task 1a")
    def test_reference_state_x_persists(self):
        self.s.assert_reference_state_is_y("task 1a")
        self.s.assert_reference_state_is_z("task 1a")
