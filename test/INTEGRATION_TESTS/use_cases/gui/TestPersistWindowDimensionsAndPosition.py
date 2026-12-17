import pytest

from test.scenario import Scenario


class TestPersistWindowDimensionsAndPosition():
    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        request.cls.s = (
            Scenario()
            # ARRANGE
            .with_test_app().disable_system_services()
            # ACT
            .persist_window_dimensions_and_position(1234, 987, 567, 678)
        )
        yield

    def test_get_persisted_window_dimensions_and_position(self):
        assert self.s.get_persisted_window_dimensions_and_position() == (1234, 987, 567, 678)