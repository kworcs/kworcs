import pytest
from test.scenario import Scenario


class TestSaveLanguageLocaleInAppConfig:
    # same as above. find out what the difference is, which one is actually being used, which is dead code, which is perhaps a service and not a use case
    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        request.cls.s = (
            Scenario()
            .with_test_app().disable_system_services()
        )
        yield

    def test_default_language(self):
        assert self.s.get_configured_language() == "English"

    def test_can_persist_language(self):
        self.s.set_selected_app_language("Deutsch")
        assert self.s.get_configured_language() == "Deutsch"
