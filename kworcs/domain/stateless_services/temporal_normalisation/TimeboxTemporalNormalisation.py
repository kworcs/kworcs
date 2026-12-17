import logging
from dataclasses import dataclass
from datetime import timedelta, datetime
from typing import List
from zoneinfo import ZoneInfo

from kworcs.application.Logging.KLogger import KLogger
from kworcs.application.Logging.LogCategories import LogCategory
from kworcs.domain.Util.ZonedTime import ZonedTime
from kworcs.domain.Util.utc_datetime import utc_datetime
from kworcs.domain.use_cases.domain.TimezoneMgr import TimezoneMgr
from kworcs.infrastructure.database.repositories.AppStateRepo import AppStateRepo
from kworcs.infrastructure.database.repositories.RepoMediator import RepoMediator
from kworcs.infrastructure.database.repositories.TimeEntryRepo import TimeEntryDto, TimeEntryRepo
from kworcs.infrastructure.database.repositories.TimeboxRepo import TimeboxDto, TimeboxRepo
from kworcs.infrastructure.database.repositories.DailyTaskStatsRepo import DailyTaskStatsRepo
from kworcs.infrastructure.database.repositories.DayBoundedTimeEntryRepo import DayBoundedTimeEntryDto, \
    DayBoundedTimeEntryRepo
from kworcs.infrastructure.database.repositories.DayBoundedTimeboxRepo import DayBoundedTimeboxRepo, \
    DayBoundedTimeboxDto
from kworcs.infrastructure.database.repositories.PeriodRepo import PeriodRepo

DAY_BOUNDARY_HOUR = 4
DAY_OFFSET = timedelta(hours=DAY_BOUNDARY_HOUR)


@dataclass
class TimeboxTemporalNormalisation: # This splits TE and TB along a 4am day boundary, and assigns a logical day period ID which encompasses 4am - 4am
    time_entry_repo : TimeEntryRepo
    timebox_repo: TimeboxRepo
    period_repo: PeriodRepo
    day_bounded_time_entry_repo : DayBoundedTimeEntryRepo
    day_bounded_timebox_repo: DayBoundedTimeboxRepo
    daily_task_stats_repo: DailyTaskStatsRepo
    app_state_repo : AppStateRepo
    repo_mediator : RepoMediator
    timezone_mgr : TimezoneMgr

    def __post_init__(self): self.logger = KLogger( logging.getLogger(__name__) )

    def execute(self):
        checkpoint = self.app_state_repo.get_checkpoint_temporal_normalisation_processed()
        all_unprocessed_timeboxes = self.timebox_repo.list_all_TemporalNormalisation_unprocessed(checkpoint)
        n_timeboxes = len(all_unprocessed_timeboxes)
        self.logger.info(LogCategory.GENERAL, "Temporally normalising %d timeboxes", n_timeboxes)

        for tb in all_unprocessed_timeboxes:
            if tb.started_at_ms is not None and tb.ended_at_ms is not None:
                tb_zoneinfo = self.timezone_mgr.get_zoneinfo_by_id(tb.timezone_id)
                if self.needs_splitting(tb, tb_zoneinfo):
                    self.convert_to_day_bounded_with_splits(
                        tb, self.time_entry_repo,
                        self.period_repo,
                        self.day_bounded_timebox_repo,
                        self.day_bounded_time_entry_repo,
                        self.app_state_repo,
                        tb_zoneinfo
                    )
                else:
                    self.convert_to_day_bounded(
                        tb, self.time_entry_repo,
                        self.period_repo,
                        self.day_bounded_timebox_repo,
                        self.day_bounded_time_entry_repo,
                        self.app_state_repo,
                        tb_zoneinfo
                    )

    @staticmethod
    def next_timezone_4am_boundary_as_epoch_ms(epoch_ms: int, zoneinfo: ZoneInfo) -> datetime:
        """
        Return the next 04:00 Europe/Berlin boundary strictly after dt.

        dt must be timezone-aware and in UTC.
        Returns a timezone-aware UTC datetime.
        """
        if zoneinfo is None: raise ValueError("zoneinfo must be specified to determine day boundary for Epoch_ms value")
        local_dt = ZonedTime(epoch_ms, zoneinfo=zoneinfo).datetime
        boundary = local_dt.replace(
            hour=DAY_BOUNDARY_HOUR,
            minute=0,
            second=0,
            microsecond=0,
        )
        if local_dt >= boundary: boundary += timedelta(days=1)
        return ZonedTime(boundary.astimezone(ZoneInfo("UTC"))).epoch_ms

    @staticmethod
    def needs_splitting(timebox, zoneinfo: ZoneInfo):

        #time_zone = timebox.timezone_id if timebox.timezone_id else "Europe/Berlin"
        boundary_utc = TimeboxTemporalNormalisation.next_timezone_4am_boundary_as_epoch_ms(timebox.started_at_ms,
                                                                                           zoneinfo)
        boundary_epoch_ms = ZonedTime(boundary_utc).epoch_ms
        return timebox.ended_at_ms >= boundary_epoch_ms

    def split_timebox(
            self,
            tb: TimeboxDto,
            day_bounded_dates_repo,
            day_bounded_timebox_repo,
            app_state_repo: AppStateRepo,
            tb_zoneinfo: ZoneInfo
    ) -> List[DayBoundedTimeboxDto]:
        boundary = TimeboxTemporalNormalisation.next_timezone_4am_boundary_as_epoch_ms(
            tb.started_at_ms,
            tb_zoneinfo
        )
        # split timebox into two at day boundary (4am)
        period_ids_1 = day_bounded_dates_repo.get_all_period_ids_for_date(
            tb.started_at_ms,
            tb_zoneinfo
        )
        dbtb1 = DayBoundedTimeboxDto(
            orig_timebox_id=tb.id,
            task_id=tb.task_id,
            started_at_ms=tb.started_at_ms,
            ended_at_ms=boundary,
            day_id=period_ids_1.day_id,
            week_id=period_ids_1.week_id,
            month_id=period_ids_1.month_id,
            quarter_id=period_ids_1.quarter_id,
            year_id=period_ids_1.year_id,
            timezone_id=tb.timezone_id
        )
        dbtb1.id = day_bounded_timebox_repo.add_record(dbtb1)
        period_ids_2 = day_bounded_dates_repo.get_all_period_ids_for_date(
            boundary,
            tb_zoneinfo
        )
        dbtb2 = DayBoundedTimeboxDto(
            orig_timebox_id=tb.id,
            task_id=tb.task_id,
            started_at_ms=boundary,
            ended_at_ms=tb.ended_at_ms,
            day_id=period_ids_2.day_id,
            week_id=period_ids_2.week_id,
            month_id=period_ids_2.month_id,
            quarter_id=period_ids_2.quarter_id,
            year_id=period_ids_2.year_id,
            timezone_id=tb.timezone_id
        )
        dbtb2.id = day_bounded_timebox_repo.add_record(dbtb2)
        app_state_repo.set_checkpoint_timebox_temporal_normalisation_processed(tb.id)
        return dbtb1, dbtb2

    def split_time_entry(self, te: TimeEntryDto, zoneinfo, timezone_id) -> List[DayBoundedTimeEntryDto]:
        boundary = TimeboxTemporalNormalisation.next_timezone_4am_boundary_as_epoch_ms(te.started_at_ms, zoneinfo)
        boundary_epoch_ms = ZonedTime(boundary).epoch_ms
        # split timebox into two at boundary (4am)

        te1 = TimeEntryDto(
            id=None,  # will be set when persisted to DB
            timebox_id=te.timebox_id,
            task_id=te.task_id,
            started_at_ms=te.started_at_ms,
            ended_at_ms=boundary_epoch_ms,
            timezone_id=timezone_id
        )
        te1.calculate_duration()

        te2 = TimeEntryDto(
            id=None,  # will be set when persisted to DB
            timebox_id=te.timebox_id,
            task_id=te.task_id,
            started_at_ms=boundary_epoch_ms,
            ended_at_ms=te.ended_at_ms,
            timezone_id=timezone_id
        )
        te2.calculate_duration()
        return te1, te2

    def determine_strider(self, time_entries: List[TimeEntryDto], boundary: datetime):
        boundary_epoch_ms = ZonedTime(boundary).epoch_ms
        for index, time_entry in enumerate(time_entries):
            if time_entry.started_at_ms < boundary_epoch_ms and time_entry.ended_at_ms > boundary_epoch_ms:
                return index
        # not found, perhaps because absent during day boundary
        return -1

    def convert_to_day_bounded_with_splits(
            self,
            timebox: TimeboxDto,
            time_entry_repo: TimeEntryRepo,
            period_repo: PeriodRepo,
            day_bounded_timebox_repo: DayBoundedTimeboxRepo,
            day_bounded_time_entry_repo: DayBoundedTimeEntryRepo,
            app_state_repo: AppStateRepo,
            tb_zoneinfo: ZoneInfo
    ):
        time_entries: List[TimeEntryDto] = time_entry_repo.get_by_timebox_id(timebox.id)
        tb_1, tb_2 = self.split_timebox(timebox, period_repo, day_bounded_timebox_repo, app_state_repo, tb_zoneinfo)

        boundary = TimeboxTemporalNormalisation.next_timezone_4am_boundary_as_epoch_ms(timebox.started_at_ms,
                                                                                       tb_zoneinfo)
        boundary_ms = ZonedTime(boundary).epoch_ms
        index = self.determine_strider(time_entries, boundary)
        if index != -1:
            # split and replace the strider
            time_entry_to_split = time_entries[index]
            te1, te2 = self.split_time_entry(time_entry_to_split, tb_zoneinfo, timebox.timezone_id)
            # remove time_entries[index] which has been split
            time_entries.remove(time_entry_to_split)
            # insert te1, te2 at time_entries[index]
            time_entries.insert(index, te2)
            time_entries.insert(index, te1)

        previous_time_entry = None
        previous_day_bound_time_entry = None
        for time_entry in time_entries:
            if previous_time_entry:
                previous_time_entry_ended_at = previous_time_entry.ended_at_ms
            else:
                previous_time_entry_ended_at = None
            dbte = DayBoundedTimeEntryDto.from_time_entry(time_entry, previous_time_entry_ended_at)

            if dbte.started_at_ms < boundary_ms:
                dbtb = tb_1
            else:
                dbtb = tb_2
            dbte.timebox_id = dbtb.id

            # for the unlikely but possible case that there is an absence straddling the boundary
            if not previous_time_entry is None:
                if previous_time_entry.ended_at_ms < boundary_ms and time_entry.started_at_ms > boundary_ms:  # note: not GE or LE, but GT and LT (because a non split absence would not land on the boundary)
                    # do a delta between previous_time_entry.ended_at_ms and the boundary
                    absence_before_boundary_delta_ms = boundary_ms - previous_time_entry.ended_at_ms
                    absence_after_boundary_delta_ms = time_entry.started_at_ms - boundary_ms
                    previous_day_bound_time_entry.absence_ms += absence_before_boundary_delta_ms
                    tb_1.absence_ms += absence_before_boundary_delta_ms
                    tb_2.absence_ms -= absence_before_boundary_delta_ms
                    day_bounded_time_entry_repo.save_durations(previous_day_bound_time_entry)
                    day_bounded_timebox_repo.save_durations(tb_1)
                    day_bounded_timebox_repo.save_durations(tb_2)

            day_bounded_time_entry_repo.add_record(dbte)
            dbtb.duration_ms += dbte.duration_ms
            dbtb.absence_ms += dbte.absence_ms
            previous_time_entry = time_entry
            previous_day_bound_time_entry = dbte

        for dbtb in [tb_1, tb_2]:
            day_bounded_timebox_repo.save_durations(dbtb)

    def calculate_day_bound_timebox_durations(
            self,
            dbtb: DayBoundedTimeboxDto,
            day_bounded_time_entry_repo: DayBoundedTimeEntryRepo
    ):
        dbte_list = day_bounded_time_entry_repo.get_by_timebox_id(dbtb.id)
        sum_dbte_duration = 0
        sum_dbte_absence = 0
        for dbte in dbte_list:
            sum_dbte_duration += dbte.duration_ms
            sum_dbte_absence += dbte.absence_ms
        dbtb.duration_ms = sum_dbte_duration
        dbtb.absence_ms = sum_dbte_duration

    def convert_to_day_bounded(
            self,
            timebox: TimeboxDto,
            time_entry_repo: TimeEntryRepo,
            period_repo: PeriodRepo,
            day_bounded_timebox_repo: DayBoundedTimeboxRepo,
            day_bounded_time_entry_repo: DayBoundedTimeEntryRepo,
            app_state_repo: AppStateRepo,
            tb_zoneinfo: ZoneInfo
    ):
        #self.logger.info("Temporally normalising %d timeboxes", n_timeboxes)
        time_entries: List[TimeEntryDto] = time_entry_repo.get_by_timebox_id(timebox.id)
        dbtb = DayBoundedTimeboxDto.from_timebox(timebox, period_repo, tb_zoneinfo)
        day_bounded_timebox_repo.add_record(dbtb)  # sets the id
        previous_time_entry = None
        sum_duration = 0
        sum_absence = 0
        for time_entry in time_entries:
            if time_entry.started_at_ms is not None and time_entry.ended_at_ms is not None:
                if previous_time_entry:
                    previous_time_entry_ended_at = previous_time_entry.ended_at_ms
                else:
                    previous_time_entry_ended_at = None
                dbte = DayBoundedTimeEntryDto.from_time_entry(time_entry, previous_time_entry_ended_at)
                dbte.timebox_id = dbtb.id
                sum_duration += dbte.duration_ms
                sum_absence += dbte.absence_ms
                day_bounded_time_entry_repo.add_record(dbte)
                previous_time_entry = time_entry
        dbtb.absence_ms = sum_absence
        dbtb.duration_ms = sum_duration

        day_bounded_timebox_repo.save_durations(dbtb)
        app_state_repo.set_checkpoint_timebox_temporal_normalisation_processed(timebox.id)

    def logical_date(self, dt: datetime) -> datetime:
        shifted = dt - DAY_OFFSET
        return utc_datetime(shifted.year, shifted.month, shifted.day)

    def logical_date_epoch_ms(self, dt: datetime) -> int:
        return ZonedTime(self.logical_date(dt)).epoch_ms