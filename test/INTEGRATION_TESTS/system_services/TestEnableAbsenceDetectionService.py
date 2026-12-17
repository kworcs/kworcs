import pytest
from test.scenario import Scenario


class TestEnableAbsenceDetectionService:
    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        request.cls.s = (
            Scenario()
            # ARRANGE
            .with_test_app() #.disable_system_services()
            .assert_persisted_absence_detection_service_active(True)
            .disable_absence_detection_service().assert_persisted_absence_detection_service_active(False)
            # ACT
            .enable_absence_detection_service()
        )
        yield
    def test_enable(self): 
        assert self.s.app_query.get_persisted_absence_detection_service_active() is True
