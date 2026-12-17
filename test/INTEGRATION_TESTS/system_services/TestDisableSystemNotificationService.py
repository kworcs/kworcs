import pytest
from test.scenario import Scenario


class TestDisableSystemNotificationService:
    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        request.cls.s = (
            Scenario()
            # ARRANGE
            .with_test_app()#.disable_system_services()
            .assert_persisted_system_notification_service_active(True)
            # ACT
            .disable_system_notification_service()
        )
        yield
    def test_disable(self): 
        assert self.s.get_persisted_system_notification_service_active() is False
