import pytest
from test.scenario import Scenario


class TestKeepExistingDocumentEdited:
    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        request.cls.s = (
            Scenario()
            # ARRANGE
            .with_test_app().disable_system_services()
            .with_6_tasks().select_task("task 1a")
            .fsm_dispatch_start_selected_task()
            .append_workbook("task 1a", "edit_1_workbook").append_reference("task 1a", "edit_1_reference")
            .set_w_workbook("task 1a").set_w_reference("task 1a")
            .fsm_dispatch_end_timebox()
            .set_x_workbook("task 1a").set_x_reference("task 1a")
            .fsm_dispatch_start_selected_task()
            # ACT
            .append_workbook("task 1a", "edit_2_workbook").append_reference("task 1a", "edit_2_reference")
            .set_y_workbook("task 1a").set_y_reference("task 1a")
            .fsm_dispatch_end_timebox()
            .set_z_workbook("task 1a").set_z_reference("task 1a")
        )
        yield

    # no longer creating documents with task start. Todo: explicitly create the documents with call to open_workbook_document
    # def test_workbook_exists(self):
    #     assert self.s.workbook_exists("task 1a")
    # def test_reference_exists(self):
    #     assert self.s.reference_exists("task 1a")
    def test_log_state_y_persists(self): self.s.assert_workbook_state_is_y("task 1a")
    def test_reference_state_y_persists(self): self.s.assert_reference_state_is_y("task 1a")
    def test_log_state_z_persists(self): self.s.assert_workbook_state_is_z("task 1a")
    def test_reference_state_z_persists(self): self.s.assert_reference_state_is_z("task 1a")
