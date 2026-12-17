import pytest
from test.scenario import Scenario


class TestResetServiceCalledFlags:
    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        request.cls.s = (
            Scenario()
            .with_test_app().disable_system_services()
            # ACT
            .reset_service_called_flags()
        )
        yield
    def test_get_obsidian_service_called(self): 
        assert self.s.get_obsidian_service_called() == False
    def test_get_system_notification_service_called(self): 
        assert self.s.get_system_notification_service_called() == False
    def test_get_absence_detection_started(self): 
        assert self.s.get_absence_detection_started() == False
