from dataclasses import dataclass
from datetime import datetime, date, timedelta
from typing import List

from kworcs.infrastructure.database.dto.periods import AvailablePeriods
from kworcs.domain.Util.ZonedTime import ZonedTime
from kworcs.domain.Util.utc_datetime import utc_datetime
from kworcs.infrastructure.database.repositories.PeriodRepo import PeriodRepo, PeriodDto

@dataclass()
class PeriodManager:
    available_periods : AvailablePeriods
    all_logical_dates: List[PeriodDto]

    day_dates : List[PeriodDto]
    week_dates : List[PeriodDto]
    month_dates : List[PeriodDto]
    quarter_dates : List[PeriodDto]
    year_dates :  List[PeriodDto]

    day_dates_str: List[str]
    week_dates_str: List[str]
    month_dates_str: List[str]
    quarter_dates_str: List[str]
    year_dates_str: List[str]

    def __init__(self, date_repo: PeriodRepo):
        self.date_repo = date_repo

        self.all_logical_dates = []

        self.day_dates = []
        self.week_dates = []
        self.month_dates = []
        self.quarter_dates = []
        self.year_dates = []

        self.day_dates_str = []
        self.week_dates_str = []
        self.month_dates_str = []
        self.quarter_dates_str = []
        self.year_dates_str = []

        self.day_dates = self.date_repo.get_dates_by_period("day")
        self.week_dates = self.date_repo.get_dates_by_period("week")
        self.month_dates = self.date_repo.get_dates_by_period("month")
        self.quarter_dates = self.date_repo.get_dates_by_period("quarter")
        self.year_dates = self.date_repo.get_dates_by_period("year")
        self.set_day_dates(self.day_dates)
        self.set_week_dates(self.week_dates)
        self.set_month_dates(self.month_dates)
        self.set_quarter_dates(self.quarter_dates)
        self.set_year_dates(self.year_dates)

    def get_date_id(self, dt : datetime):
        if self.date_repo.contains_logical_date(dt):
            return self.date_repo.get_logical_date_id()
        else:
            return self.date_repo.add_logical_date(dt)

    def get_date_dto(self, dt : datetime):
        if not self.date_repo.contains_logical_date(dt):
            return self.date_repo.get_logical_date_id()
        else:
            return self.date_repo.get_logical_date_dto(dt)

    @classmethod
    def get_period_start_date(
            cls,
            started_at_ms : int,
            period_type: str,
    ) -> date:
        dt = ZonedTime(started_at_ms).datetime
        match period_type:
            case "day": return utc_datetime(dt.year, dt.month, dt.day, hour=4, minute=0)
            case "week":
                wd = dt.weekday()
                result = dt.date() - timedelta(days=wd)
                return result
            case "month": return date(year=dt.year, month=dt.month, day=1)
            case "quarter":
                if dt.month <=3:     quarter_month=1
                elif dt.month <=6:   quarter_month=4
                elif dt.month <=9:   quarter_month=7
                elif dt.month <= 12: quarter_month = 10
                else:
                    raise ValueError(f"month must be between 1 and 12 {dt.month}")
                return date(year=dt.year, month=quarter_month, day=1)
            case "year": return date(year=dt.year, month=1, day=1)
            case _: raise ValueError( f"Unsupported period_type={period_type}" )

    def dto_list_to_str_list(self, dto_list : List[PeriodDto]): return [dto.to_date_string() for dto in dto_list]

    def set_day_dates(self, dto_list):
        self.day_dates = dto_list
        self.day_dates_str = self.dto_list_to_str_list(dto_list)
        self.day_dates_str.sort()

    def set_week_dates(self, dto_list):
        self.week_dates = dto_list
        self.week_dates_str = self.dto_list_to_str_list(dto_list)
        self.week_dates_str.sort()

    def set_month_dates(self, dto_list):
        self.month_dates = dto_list
        self.month_dates_str = self.dto_list_to_str_list(dto_list)
        self.month_dates_str.sort()

    def set_quarter_dates(self, dto_list):
        self.quarter_dates = dto_list
        self.quarter_dates_str = self.dto_list_to_str_list(dto_list)
        self.quarter_dates_str.sort()

    def set_year_dates(self, dto_list):
        self.year_dates = dto_list
        self.year_dates_str = self.dto_list_to_str_list(dto_list)
        self.year_dates_str.sort()

    def get_start_dates_by_period_type(self, period_type):
        if not period_type in ["day", "week", "month", "quarter", "year"]:
            raise ValueError("Period type not supported")
        match period_type:
            case "day": return self.day_dates_str
            case "week": return self.week_dates_str
            case "month": return self.month_dates_str
            case "quarter": return self.quarter_dates_str
            case "year": return self.year_dates_str

    @classmethod
    def get_all_period_start_dates(cls, all_dates : List[PeriodDto], period_type):
        uniq_dates = set()
        for this_date in all_dates:
            period_start_date = PeriodManager.get_period_start_date(this_date.logical_period_start_ms, period_type)
            uniq_dates.add(period_start_date)
        return uniq_dates

    def add(self, date_dto): self.all_logical_dates.append(date_dto)

    def set_available_periods(self, available_periods: AvailablePeriods): self.available_periods = available_periods

    def get_available_periods(self): return self.available_periods


