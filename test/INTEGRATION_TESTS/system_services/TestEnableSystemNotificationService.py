import pytest
from test.scenario import Scenario

class TestEnableSystemNotificationService:
    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        request.cls.s = (
            Scenario()
            # ARRANGE
            .with_test_app()#.disable_system_services()
            .assert_persisted_system_notification_service_active(True)
            .disable_system_notification_service().assert_persisted_system_notification_service_active(False)
            # ACT
            .enable_system_notification_service()
        )
        yield
    def test_enable(self): 
        assert self.s.get_persisted_system_notification_service_active() is True
