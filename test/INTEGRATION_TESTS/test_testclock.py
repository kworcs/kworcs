import pytest

from test.scenario import Scenario
from kworcs.domain.Util.utc_datetime import utc_datetime


class TestTestClock:
    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        request.cls.s = (
            Scenario()
            # ARRANGE
            .with_test_app()
            # ACT
        )
        yield

    def test_initial_time(self):
        assert self.s.assert_time(utc_datetime(2026,1,1,9,0))

    def test_advance_5(self): self.s.clock_advance_minutes(5).assert_time(utc_datetime(2026, 1, 1, 9, 5))

    def test_advance_10(self): self.s.clock_advance_minutes(10).assert_time(utc_datetime(2026, 1, 1, 9, 15))
