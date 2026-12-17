import pytest

from test.scenario import Scenario


class TestRevertExisingDocumentNotEdited:
    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        request.cls.s = (
            Scenario()
            # ARRANGE
            .with_test_app().disable_system_services()
            .with_6_tasks().select_task("task 1a")
            .set_w_workbook("task 1a").set_w_reference("task 1a") # should be None
            .fsm_dispatch_start_selected_task()
            .append_workbook("task 1a", "abcdefghijklmnopqrstuvwxyz").append_reference("task 1a", "zyxwvutsrqponmlkjihgfedcba")
            .set_x_workbook("task 1a").set_x_reference("task 1a")
            .fsm_dispatch_end_timebox()
            .set_y_workbook("task 1a").set_y_reference("task 1a")
            # ACT
            .fsm_dispatch_start_selected_task()
            .set_z_workbook("task 1a").set_z_reference("task 1a")
            .fsm_dispatch_end_timebox()

        )
        yield
    def test_orig_state_is_none(self):
        assert self.s.get_w_workbook("task 1a") is None
        assert self.s.get_w_reference("task 1a") is None
    def test_existing_workbook_reverted(self): self.s.assert_workbook_state_is_y("task 1a")
    def test_existing_reference_edits_remain(self):
        self.s.assert_reference_state_is_y("task 1a")
        self.s.assert_reference_state_is_z("task 1a")