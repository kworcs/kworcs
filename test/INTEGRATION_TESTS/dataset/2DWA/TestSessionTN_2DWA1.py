import pytest
from test.scenario import Scenario

class TestSessionTN_2DWA1:
    @pytest.fixture(autouse=True, scope="class")
    def setup(self, request):
        request.cls.s = (
            Scenario()
            .with_test_app().disable_system_services()
            .two_days_with_abenses_1()
            .session_temporal_normalisation()
        )
        yield

    def test_timezone_count(self):
        assert self.s.app_query.timezone_repo.get_row_count() > 0

    def test_source_session_count(self):
        assert self.s.app_query.session_repo.get_row_count() == 2

    def test_day_bounded_session_count(self):
        assert self.s.app_query.day_bounded_session_repo.get_row_count() == 2

    def test_each_source_session_has_one_day_bounded_session(self):
        sessions = self.s.app_query.session_repo.get_dto_vector()
        db_sessions = self.s.app_query.day_bounded_session_repo.get_dto_vector()
        for session in sessions:
            matching = [
                dbs for dbs in db_sessions
                if dbs.session_id == session.id
            ]
            assert len(matching) == 1

    def test_day_bounded_sessions_do_not_cross_logical_day(self):
        db_sessions = self.s.app_query.day_bounded_session_repo.get_dto_vector()
        for dbs in db_sessions:
            assert dbs.day_id == self.s.app_query.period_repo.get_all_period_ids_for_date(
                dbs.started_at_ms,
                self.s.app_query.timezone_mgr.get_zoneinfo_by_id(dbs.timezone_id)
            ).day_id

            assert dbs.day_id == self.s.app_query.period_repo.get_all_period_ids_for_date(
                dbs.ended_at_ms - 1,
                self.s.app_query.timezone_mgr.get_zoneinfo_by_id(dbs.timezone_id)
            ).day_id

    def test_source_session_durations(self):
        sessions = self.s.app_query.session_repo.get_dto_vector()
        for session in sessions:
            duration_ms = session.ended_at_ms - session.started_at_ms
            assert duration_ms == 60 * 60 * 1000

    def test_absence_count(self):
        absences = self.s.app_query.absence_repo.get_dto_vector()
        assert len(absences) == 4

    def test_day_bounded_absence_count(self):
        db_absences = self.s.app_query.day_bounded_absence_repo.get_dto_vector()
        assert len(db_absences) == 4

    def test_each_absence_maps_to_existing_db_session(self):
        db_sessions = self.s.app_query.day_bounded_session_repo.get_dto_vector()
        db_session_ids = {session.id for session in db_sessions}
        db_absences = self.s.app_query.day_bounded_absence_repo.get_dto_vector()
        for absence in db_absences:
            assert absence.db_session_id in db_session_ids

    def test_each_source_absence_has_one_day_bounded_absence(self):
        absences = self.s.app_query.absence_repo.get_dto_vector()
        db_absences = self.s.app_query.day_bounded_absence_repo.get_dto_vector()
        for absence in absences:
            matching = [
                dbw for dbw in db_absences
                if dbw.orig_absence_id == absence.id
            ]
            assert len(matching) == 1

    def test_absence_durations(self):
        db_absences = self.s.app_query.day_bounded_absence_repo.get_dto_vector()
        expected_duration_ms = 5 * 60 * 1000
        for absence in db_absences:
            assert absence.ended_at_ms - absence.started_at_ms == expected_duration_ms

    def test_absences_do_not_cross_logical_day(self):
        db_absences = self.s.app_query.day_bounded_absence_repo.get_dto_vector()
        for absence in db_absences:
            start_periods = self.s.app_query.period_repo.get_all_period_ids_for_date(
                absence.started_at_ms,
                self.s.app_query.timezone_mgr.get_zoneinfo_by_id(absence.timezone_id)
            )
            end_periods = self.s.app_query.period_repo.get_all_period_ids_for_date(
                absence.ended_at_ms - 1,
                self.s.app_query.timezone_mgr.get_zoneinfo_by_id(absence.timezone_id)
            )
            assert absence.day_id == start_periods.day_id
            assert absence.day_id == end_periods.day_id

    def test_absences_belong_to_correct_session(self):
        db_sessions = self.s.app_query.day_bounded_session_repo.get_dto_vector()
        db_absences = self.s.app_query.day_bounded_absence_repo.get_dto_vector()
        for absence in db_absences:
            session = next(
                s for s in db_sessions
                if s.id == absence.db_session_id
            )
            assert session.started_at_ms <= absence.started_at_ms < session.ended_at_ms
            assert session.started_at_ms < absence.ended_at_ms <= session.ended_at_ms

    def test_absence_timezone_id_matches_session(self):
        sessions = self.s.app_query.session_repo.get_dto_vector()
        for session in sessions:
            absences = self.s.app_query.absence_repo.get_dto_vector_where("session_id", session.id)
            assert len(absences) > 0
            for absence in absences:
                assert absence.timezone_id == session.timezone_id

    def test_db_session_timezone_id_matches_session(self):
        sessions = self.s.app_query.session_repo.get_dto_vector()
        for session in sessions:
            db_sessions = self.s.app_query.day_bounded_session_repo.get_dto_vector_where("session_id", session.id)
            assert len(db_sessions) > 0
            for db_session in db_sessions:
                assert db_session.timezone_id == session.timezone_id

    def test_db_absence_timezone_id_matches_session(self):
        sessions = self.s.app_query.session_repo.get_dto_vector()
        for session in sessions:
            db_absences = self.s.app_query.day_bounded_absence_repo.get_dto_vector_where("session_id", session.id)
            assert len(db_absences) > 0
            for db_absence in db_absences:
                assert db_absence.timezone_id == session.timezone_id


    def test_temporal_normalisation_is_idempotent(self):
        db_sessions_before = self.s.app_query.day_bounded_session_repo.get_dto_vector()
        db_absences_before = self.s.app_query.day_bounded_absence_repo.get_dto_vector()
        self.s.session_temporal_normalisation()
        db_sessions_after = self.s.app_query.day_bounded_session_repo.get_dto_vector()
        db_absences_after = self.s.app_query.day_bounded_absence_repo.get_dto_vector()
        assert len(db_sessions_after) == len(db_sessions_before)
        assert len(db_absences_after) == len(db_absences_before)

