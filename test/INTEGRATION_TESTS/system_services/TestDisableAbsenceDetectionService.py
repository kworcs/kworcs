import pytest
from test.scenario import Scenario


class TestDisableAbsenceDetectionService:
    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        request.cls.s = (
            Scenario()
            # ARRANGE
            .with_test_app() #.disable_system_services()
            .assert_persisted_absence_detection_service_active(True)
            # ACT
            .disable_absence_detection_service()
        )
        yield
    def test_disable(self): 
        assert self.s.app_query.get_persisted_absence_detection_service_active() is False
