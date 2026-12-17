import pytest
from test.scenario import Scenario


class TestToggleEnableAbsenceDetectionService:
    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        request.cls.s = (
            Scenario()
            # ARRANGE
            .with_test_app().disable_system_services()
            .assert_task_count(0)
            .with_1_task()
            .assert_absence_detection_enabled_on_task(1, True)
            # ACT
            .toggle_enable_absence_detection_on_task(1)
        )
        yield

    def test_absence_detection_toggle(self):
        self.s.assert_absence_detection_enabled_on_task(1, False)
        self.s.toggle_enable_absence_detection_on_task(1)
        self.s.assert_absence_detection_enabled_on_task(1, True)
        self.s.toggle_enable_absence_detection_on_task(1)
        self.s.assert_absence_detection_enabled_on_task(1, False)
        self.s.toggle_enable_absence_detection_on_task(1)
        self.s.assert_absence_detection_enabled_on_task(1, True)
    def test_start_timebox_with_absence_detection_enabled(self):
        self.s.assert_absence_detection_enabled_on_task(1, True)
        self.s.reset_system_service_call_state_manager()
        self.s.set_selected_task(task_id=1, domain_id=self.s.ctx.domain_1_id)
        self.s.start_selected_timebox()
    def test_start_timebox_with_absence_detection_disabled(self):
        self.s.reset_system_service_call_state_manager()
        self.s.toggle_enable_absence_detection_on_task(1)
        self.s.assert_absence_detection_enabled_on_task(1, False)
        self.s.set_selected_task(task_id=1, domain_id=self.s.ctx.domain_1_id)
        self.s.start_selected_timebox()
        # detect whether absence detection started
        assert self.s.get_absence_detection_started() == False
