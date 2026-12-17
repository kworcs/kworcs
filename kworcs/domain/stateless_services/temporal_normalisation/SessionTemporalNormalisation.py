import logging
from dataclasses import dataclass
from datetime import timedelta, datetime
from typing import List
from zoneinfo import ZoneInfo

from kworcs.domain.Util.ZonedTime import ZonedTime
from kworcs.domain.Util.utc_datetime import utc_datetime
from kworcs.domain.stateless_services.temporal_normalisation.TimeboxTemporalNormalisation import \
    TimeboxTemporalNormalisation
from kworcs.domain.use_cases.domain.TimezoneMgr import TimezoneMgr
from kworcs.infrastructure.database.repositories.AppStateRepo import AppStateRepo
from kworcs.infrastructure.database.repositories.DayBoundedSessionRepo import DayBoundedSessionRepo, DbSessionDto
from kworcs.infrastructure.database.repositories.DayBoundedAbsenceRepo import DayBoundedAbsenceRepo, \
    DbAbsenceDto
from kworcs.infrastructure.database.repositories.SessionRepo import SessionRepo, SessionDto
from kworcs.infrastructure.database.repositories.TimeEntryRepo import TimeEntryDto
from kworcs.infrastructure.database.repositories.PeriodRepo import PeriodRepo
from kworcs.infrastructure.database.repositories.AbsenceRepo import AbsenceRepo, AbsenceDto

DAY_BOUNDARY_HOUR = 4
DAY_OFFSET = timedelta(hours=DAY_BOUNDARY_HOUR)


@dataclass(frozen=True)
class SessionTemporalNormalisation:

    period_repo: PeriodRepo
    app_state_repo: AppStateRepo
    session_repo: SessionRepo
    day_bound_session_repo: DayBoundedSessionRepo
    absence_repo: AbsenceRepo
    day_bound_absence_repo: DayBoundedAbsenceRepo
    timezone_mgr: TimezoneMgr

    def execute(self):
        checkpoint = self.app_state_repo.get_checkpoint_temporal_normalisation_session_processed()
        all_sessions = self.session_repo.get_dto_vector()
        sessions = self.session_repo.get_dto_vector_where_id_gt(checkpoint)
        for session in sessions:

            if session.started_at_ms is None or session.ended_at_ms is None:
                # todo: log warning
                continue

            session_zoneinfo = self.timezone_mgr.get_zoneinfo_by_id(session.timezone_id)
            self.convert_session_to_day_bounded(
                session=session,
                absences_repo=self.absence_repo,
                period_repo=self.period_repo,
                db_session_repo=self.day_bound_session_repo,
                db_absences_repo=self.day_bound_absence_repo,
                session_zoneinfo=session_zoneinfo
            )
            checkpoint+=1
            self.app_state_repo.set_checkpoint_temporal_normalisation_session_processed(checkpoint)

    def split_session(
            self,
            session: SessionDto,
            period_repo: PeriodRepo,
            db_session_repo: DayBoundedSessionRepo,
            zoneinfo : ZoneInfo
    ) -> tuple[DbSessionDto, DbSessionDto]:

        boundary_ms = TimeboxTemporalNormalisation.next_timezone_4am_boundary_as_epoch_ms(
            session.started_at_ms,
            zoneinfo
        )

        # First part belongs to the logical day containing session.start.
        period_ids_1 = period_repo.get_all_period_ids_for_date(
            session.started_at_ms,
            zoneinfo
        )

        dbs1 = DbSessionDto(
            id=None,
            session_id=session.id,
            started_at_ms=session.started_at_ms,
            ended_at_ms=boundary_ms,
            timezone_id=session.timezone_id,
            day_id=period_ids_1.day_id,
            week_id=period_ids_1.week_id,
            month_id=period_ids_1.month_id,
            quarter_id=period_ids_1.quarter_id,
            year_id=period_ids_1.year_id,
        )
        dbs1.id = db_session_repo.add_record(dbs1)

        # Second part belongs to the logical day containing the boundary.
        period_ids_2 = period_repo.get_all_period_ids_for_date(
            boundary_ms,
            zoneinfo
        )

        dbs2 = DbSessionDto(
            id=None,
            session_id=session.id,
            started_at_ms=boundary_ms,
            ended_at_ms=session.ended_at_ms,
            timezone_id=session.timezone_id,
            day_id=period_ids_2.day_id,
            week_id=period_ids_2.week_id,
            month_id=period_ids_2.month_id,
            quarter_id=period_ids_2.quarter_id,
            year_id=period_ids_2.year_id,
        )
        dbs2.id = db_session_repo.add_record(dbs2)

        return dbs1, dbs2

    def split_absence(
            self,
            absence: AbsenceDto,
            db_session_1: DbSessionDto,
            db_session_2: DbSessionDto,
            period_repo: PeriodRepo,
            db_absences_repo: DayBoundedAbsenceRepo,
            zoneinfo : ZoneInfo
    ) -> tuple[DbAbsenceDto, DbAbsenceDto]:

        boundary_ms = TimeboxTemporalNormalisation.next_timezone_4am_boundary_as_epoch_ms(
            absence.started_at_ms,
            zoneinfo
        )

        period_ids_1 = period_repo.get_all_period_ids_for_date(
            absence.started_at_ms,
            zoneinfo
        )

        dbw1 = DbAbsenceDto(
            id=None,
            db_session_id=db_session_1.id,
            session_id=db_session_1.session_id,
            orig_absence_id=absence.id,
            started_at_ms=absence.started_at_ms,
            ended_at_ms=boundary_ms,
            timezone_id=absence.timezone_id,
            day_id=period_ids_1.day_id,
            week_id=period_ids_1.week_id,
            month_id=period_ids_1.month_id,
            quarter_id=period_ids_1.quarter_id,
            year_id=period_ids_1.year_id,
        )
        dbw1.id = db_absences_repo.add_record(dbw1)

        period_ids_2 = period_repo.get_all_period_ids_for_date(
            boundary_ms,
            zoneinfo
        )

        dbw2 = DbAbsenceDto(
            id=None,
            db_session_id=db_session_2.id,
            session_id=db_session_2.session_id,
            orig_absence_id=absence.id,
            started_at_ms=boundary_ms,
            ended_at_ms=absence.ended_at_ms,
            timezone_id=absence.timezone_id,
            day_id=period_ids_2.day_id,
            week_id=period_ids_2.week_id,
            month_id=period_ids_2.month_id,
            quarter_id=period_ids_2.quarter_id,
            year_id=period_ids_2.year_id,
        )
        dbw2.id = db_absences_repo.add_record(dbw2)

        return dbw1, dbw2

    def determine_strider(self,
            time_entries: List[TimeEntryDto], boundary: datetime):
        boundary_epoch_ms = ZonedTime(boundary).epoch_ms
        for index, time_entry in enumerate(time_entries):
            if time_entry.started_at_ms < boundary_epoch_ms and time_entry.ended_at_ms > boundary_epoch_ms:
                return index
        # not found, perhaps because absent during day boundary
        return -1

    def make_day_bounded_session(
            self,
            session: SessionDto,
            period_repo: PeriodRepo,
            session_zoneinfo : ZoneInfo
    ) -> DbSessionDto:

        period_ids = period_repo.get_all_period_ids_for_date(
            session.started_at_ms,
            session_zoneinfo
        )

        return DbSessionDto(
            id=None,
            session_id=session.id,
            started_at_ms=session.started_at_ms,
            ended_at_ms=session.ended_at_ms,
            timezone_id=session.timezone_id,
            day_id=period_ids.day_id,
            week_id=period_ids.week_id,
            month_id=period_ids.month_id,
            quarter_id=period_ids.quarter_id,
            year_id=period_ids.year_id,
        )

    def make_day_bounded_absence(
            self,
            absence: AbsenceDto,
            db_session: DbSessionDto,
            period_repo: PeriodRepo,
            session_zoneinfo : ZoneInfo
    ) -> DbAbsenceDto:

        period_ids = period_repo.get_all_period_ids_for_date(
            absence.started_at_ms,
            session_zoneinfo
        )

        return DbAbsenceDto(
            id=None,
            db_session_id=db_session.id,
            session_id=db_session.session_id,
            orig_absence_id=absence.id,
            started_at_ms=absence.started_at_ms,
            ended_at_ms=absence.ended_at_ms,
            timezone_id=absence.timezone_id,
            day_id=period_ids.day_id,
            week_id=period_ids.week_id,
            month_id=period_ids.month_id,
            quarter_id=period_ids.quarter_id,
            year_id=period_ids.year_id,
        )

    def convert_session_to_day_bounded(
            self,
            session: SessionDto,
            absences_repo: AbsenceRepo,
            period_repo: PeriodRepo,
            db_session_repo: DayBoundedSessionRepo,
            db_absences_repo: DayBoundedAbsenceRepo,
            session_zoneinfo: ZoneInfo
    ):

        all_absence_dtos: List[AbsenceDto] = absences_repo.get_dto_vector()
        absences: List[AbsenceDto] = absences_repo.get_by_session_id(session.id)

        if TimeboxTemporalNormalisation.needs_splitting(session, session_zoneinfo):

            dbs1, dbs2 = self.split_session(
                session,
                period_repo,
                db_session_repo,
                session_zoneinfo
            )

            boundary_ms = TimeboxTemporalNormalisation.next_timezone_4am_boundary_as_epoch_ms(
                session.started_at_ms,
                session_zoneinfo
            )

            for absence in absences:

                if absence.started_at_ms is None or absence.ended_at_ms is None:
                    continue

                if absence.ended_at_ms <= boundary_ms:
                    # Entirely before boundary.
                    day_bound_absence = self.make_day_bounded_absence(
                        absence,
                        dbs1,
                        period_repo,
                        session_zoneinfo
                    )
                    db_absences_repo.add_record(day_bound_absence)

                elif absence.started_at_ms >= boundary_ms:
                    # Entirely after boundary.
                    day_bound_absence = self.make_day_bounded_absence(
                        absence,
                        dbs2,
                        period_repo,
                        session_zoneinfo
                    )
                    db_absences_repo.add_record(day_bound_absence)

                else:
                    # absence inactivity itself straddles 04:00.
                    dbw1, dbw2 = self.split_absence(
                        absence,
                        dbs1,
                        dbs2,
                        period_repo,
                        db_absences_repo,
                        session_zoneinfo
                    )
                    db_absences_repo.add_record(dbw1)
                    db_absences_repo.add_record(dbw2)

            #app_state_repo.set_checkpoint_temporal_normalisation_session_processed(session.id)

        else:

            day_bound_session = self.make_day_bounded_session(session, period_repo, session_zoneinfo)
            db_session_repo.add_record(day_bound_session)

            for absence in absences:

                if absence.started_at_ms is None or absence.ended_at_ms is None:
                    continue

                day_bound_absence = self.make_day_bounded_absence(
                    absence,
                    day_bound_session,
                    period_repo,
                    session_zoneinfo
                )
                db_absences_repo.add_record(day_bound_absence)

            #app_state_repo.set_checkpoint_temporal_normalisation_session_processed(session.id)

    def logical_date(self, dt: datetime) -> datetime:
        shifted = dt - DAY_OFFSET
        return utc_datetime(shifted.year, shifted.month, shifted.day)

    def logical_date_epoch_ms(self, dt: datetime) -> int:
        return ZonedTime(self.logical_date(dt)).epoch_ms
