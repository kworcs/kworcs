import logging
from dataclasses import dataclass
from datetime import datetime, timedelta

from kworcs.domain.stateful_services.PeriodManager import PeriodManager
from kworcs.domain.Util.ZonedTime import ZonedTime
from kworcs.domain.Util.utc_datetime import utc_datetime_now
from kworcs.domain.use_case_facades.AppQuery import AppQuery
from kworcs.infrastructure.database.repositories.TimeboxRepo import TimeboxRepo
from kworcs.infrastructure.database.repositories.PeriodRepo import PeriodRepo, PeriodDto


def add_period_record(dt : datetime, period_type : str, period_repo, period_manager, year_period_dto, quarter_period_dto, month_period_dto, week_period_dto):
    ut = ZonedTime(dt)
    if period_repo.table_contains_period_date(period_type, dt):
        return period_repo.get_period_dto(period_type, dt)
    else:
        date_dto = PeriodDto(
                id=None,
                year=dt.year,
                month=dt.month,
                day=dt.day,
                week=dt.isocalendar()[1],
                weekday_int=dt.weekday(),
                quarter=((dt.month - 1) // 3) + 1,
                is_week_start=ut.is_week_start(),
                is_month_start=ut.is_month_start(),
                is_quarter_start=ut.is_quarter_start(),
                is_year_start=ut.is_year_start(),
                period_type=period_type,
                year_id = year_period_dto.id if year_period_dto else None,
                quarter_id = quarter_period_dto.id if quarter_period_dto else None,
                month_id = month_period_dto.id if month_period_dto else None,
                week_id = week_period_dto.id if week_period_dto else None
        )
        period_repo.add_dto(date_dto)
        return date_dto

def initialise_period_records(start_datetime, end_datetime, period_repo, period_manager):
    current = start_datetime
    year_period_dto = None
    quarter_period_dto = None
    month_period_dto = None
    week_period_dto = None
    while current.date() <= end_datetime.date():
        ut = ZonedTime(current)

        year_period_dto = add_period_record(ut.logical_year_start().datetime, "year", period_repo, period_manager, None, None, None, None)
        quarter_period_dto = add_period_record(ut.logical_quarter_start().datetime, "quarter", period_repo, period_manager, year_period_dto, None, None, None)
        month_period_dto = add_period_record(ut.logical_month_start().datetime, "month", period_repo, period_manager, year_period_dto, quarter_period_dto, None, None)
        #week_period_dto = add_period_record(ut.logical_week_start().datetime, "week", period_repo, period_manager, year_period_dto, None, None, None)
        week_period_dto = add_period_record(current, "week", period_repo, period_manager,
                                            year_period_dto, None, None, None)
        day_period_dto = add_period_record(current, "day", period_repo, period_manager, year_period_dto, quarter_period_dto, month_period_dto, week_period_dto)
        current += timedelta(days=1)

@dataclass(frozen=True)
class PopulatePeriodRecords:
    period_repo: PeriodRepo
    period_manager : PeriodManager
    timebox_repo : TimeboxRepo

    app_query : AppQuery

    def execute(self):
        logger = logging.getLogger(__name__)
        today = utc_datetime_now()
        try:
            # if self.period_repo.get_row_count() == 0:
            #     earliest_date = ZonedTime(self.timebox_repo.get_earliest_started_at()).datetime
            #     latest_date = ZonedTime(self.timebox_repo.get_latest_date()).datetime
            #     logger.debug(f"Initialising from earliest date {earliest_date}")
            #     initialise_period_records(earliest_date, latest_date, self.period_repo, self.period_manager)
            # else:
            #     max_date = ZonedTime(self.timebox_repo.get_max_started_at()).datetime
            #     logger.debug(f"Initialising from {max_date}")
            #     initialise_period_records(max_date, today, self.period_repo, self.period_manager)
            checkpoint = self.app_query.app_state_repo.get_checkpoint_temporal_normalisation_processed()
            earliest_date = ZonedTime(self.timebox_repo.get_earliest_started_at(checkpoint)).datetime
            latest_date = ZonedTime(self.timebox_repo.get_latest_date()).datetime
            logger.debug(f"Initialising from earliest date {earliest_date} to latest date {latest_date}")
            initialise_period_records(earliest_date, latest_date, self.period_repo, self.period_manager)

        except Exception as e:
            logger.info(e)

