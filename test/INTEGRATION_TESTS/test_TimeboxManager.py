import pytest

from test.scenario import Scenario

#@covers(ResumeFromAbsent)
class TestTimeboxManager:
    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        request.cls.s = (
            Scenario()
            # ARRANGE
            .with_test_app().disable_system_services()
            .with_6_tasks()
            .select_task("task 1a")

        )
        yield

    def test_time(self):
        assert self.s.app_query.get_current_timebox_length_minutes() == 0

        #test_1
        self.s.start_selected_timebox()
        self.s.clock_advance_minutes(10)
        assert self.s.app_query.get_current_timebox_length_minutes() == 10

        #test_2
        self.s.absent()
        assert self.s.app_query.get_current_timebox_length_minutes() == 10
        self.s.clock_advance_minutes(5)
        assert self.s.app_query.get_current_timebox_length_minutes() == 10

        #test_3
        self.s.resume_from_absent()
        assert self.s.app_query.get_current_timebox_length_minutes() == 10

        #test_4
        self.s.clock_advance_minutes(1)
        assert self.s.app_query.get_current_timebox_length_minutes() == 11

        #test_5
        self.s.clock_advance_minutes(1)
        assert self.s.app_query.get_current_timebox_length_minutes() == 12

