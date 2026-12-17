import pytest

from test.scenario import Scenario
from kworcs.domain.Util.utc_datetime import utc_datetime


class TestDataAggregation_1_task_1_timebox_1_time_entry_4am_and_timezone:
    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        request.cls.s = (
            Scenario()
            .with_test_app().disable_system_services()
            .clock_advance_hours(18)
            .clock_advance_minutes(55)
            .assert_time(utc_datetime(2026, 1, 2, 3, 55))
            .with_1_task().select_task("task 1")
            .fsm_dispatch_start_selected_task()
            .clock_advance_minutes(10)
            .complete_selected_task()
        )
        yield

    def test_time_entry_records_count(self):
        assert self.s.get_time_entry_record_count() == 1 # one record until TN splits it

    def test_timeboxes_records_count(self):
        assert self.s.get_timebox_record_count() == 1 # one record until TN splits it

    def test_day_boundary_time_entry_records_count(self):
        assert self.s.get_day_boundary_time_entry_record_count() == 2

    def test_day_boundary_timeboxes_records_count(self):
        assert self.s.get_day_boundary_timeboxes_record_count() == 2

    def test_dbtb1_duration_minus_absences(self): self.s.assert_dbtb_duration_minutes(1, 5)

    def test_dbtb1_duration_minutes_with_absences(self): self.s.assert_dbtb_duration_minutes_with_absences(1, 5)

    def test_dbtb1_absence_duration_minutes(self): self.s.assert_dbtb_absence_duration_minutes(1, 0)

    def test_dbtb2_duration_minus_absences(self): self.s.assert_dbtb_duration_minutes(1, 5)

    def test_dbtb2_duration_minutes_with_absences(self): self.s.assert_dbtb_duration_minutes_with_absences(1, 5)

    def test_dbtb2_absence_duration_minutes(self): self.s.assert_dbtb_absence_duration_minutes(1, 0)
    #def test_te1_timestamp_started_at_not_none(self): 
    #    assert self.s.get_time_entry_record(1).started_at_ms is not None

    #def test_te1_timestamp_ended_at_not_none(self):
    #    assert self.s.get_time_entry_record(1).ended_at_ms is not None

    #def test_tb1_timestamp_started_at_not_none(self):
    #    assert self.s.get_timebox_record(1).started_at_ms is not None

    #def test_tb1_timestamp_ended_at_not_none(self):
    #    assert self.s.get_timebox_record(1).ended_at_ms is not None

    def test_dbte1_timestamp_started_at_not_none(self):
        assert self.s.get_day_bounded_time_entry_record(1).started_at_ms is not None

    def test_dbte1_timestamp_ended_at_not_none(self):
        assert self.s.get_day_bounded_time_entry_record(1).ended_at_ms is not None

    def test_dbtb1_timestamp_started_at_not_none(self):
        dbtb = self.s.get_day_bounded_timebox_record(1)
        assert dbtb.started_at_ms is not None

    def test_dbtb1_timestamp_ended_at_not_none(self):
        dbtb = self.s.get_day_bounded_timebox_record(1)
        assert dbtb.ended_at_ms is not None
