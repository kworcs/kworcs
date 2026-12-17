from dataclasses import dataclass
from datetime import datetime
from typing import List, ClassVar
from zoneinfo import ZoneInfo

from kworcs.domain.Util.ZonedTime import ZonedTime
from kworcs.domain.Util.utc_datetime import utc_datetime
from kworcs.infrastructure.database.repositories.Repository import Repository

@dataclass(frozen=True)
class PeriodIds:
    day_id: int
    week_id: int
    month_id: int
    quarter_id: int
    year_id: int

@dataclass()
class PeriodDto:
    id : int
    year : int
    month : int
    day : int
    week : int
    weekday_int : int
    quarter : int

    is_week_start : bool
    is_month_start : bool
    is_quarter_start : bool
    is_year_start : bool
    period_type : str

    year_id : int
    quarter_id : int
    month_id : int
    week_id : int

    @staticmethod
    def from_date(date : datetime) -> "PeriodDto":
        return PeriodDto(
            year=date.year,
            month=date.month,
            day=date.day,
        )

    @staticmethod
    def from_date_str(date_str: str) -> "PeriodDto":
        date = ZonedTime(date_str).datetime
        return PeriodDto.from_date(date)

    @staticmethod
    def from_id_and_date(date_dto_id : int, date: datetime) -> "PeriodDto":
        date_dto = PeriodDto.from_date(date)
        date_dto.id = date_dto_id
        return date_dto

    def to_date(self) -> datetime:
        return utc_datetime(year=self.year, month=self.month, day=self.day)

    @staticmethod
    def from_row(row) -> "PeriodDto":
        return PeriodDto(
            id=int(row["id"]),
            year=int(row["year"]),
            month=int(row["month"]),
            day=int(row["day"]),
            week = int(row["week"]),
            weekday_int = int(row["weekday_int"]),
            quarter=int(row["quarter"]),
            is_week_start = bool(row["is_week_start"]),
            is_month_start=bool(row["is_month_start"]),
            is_quarter_start=bool(row["is_quarter_start"]),
            is_year_start = bool(row["is_year_start"]),
            period_type=row["period_type"],
            year_id=row["year_id"],
            quarter_id=row["quarter_id"],
            month_id=row["month_id"],
            week_id=row["week_id"]
        )

    def to_date_string(self) -> str:
        return f"{self.year:04d}-{self.month:02d}-{self.day:02d}"

    @classmethod
    def from_epoch_ms(cls, epoch_ms: int, period_type : str):
        ut = ZonedTime(epoch_ms)
        dt = datetime.fromtimestamp(epoch_ms / 1000)
        dto = PeriodDto(
            id=None,
            year=dt.year,
            month=dt.month,
            day=dt.day,
            week=int(dt.isocalendar()[1]),
            weekday_int=int(dt.weekday()),
            quarter=((dt.month - 1) // 3) + 1,
            is_week_start=ut.is_week_start(),
            is_month_start=ut.is_month_start(),
            is_quarter_start=ut.is_quarter_start(),
            is_year_start=ut.is_year_start()
        )
        return dto

from dataclasses import dataclass
from kworcs.infrastructure.database.DbConnection import DbConnection


@dataclass#(frozen=True)
class PeriodRepo(Repository):
    db_connection: DbConnection
    table_name: ClassVar[str] = "periods"

    def get_day_id(self, year: int, month: int, day: int) -> int:
        row = self.db_connection.connection.execute("""
            SELECT id FROM periods
            WHERE period_type = 'day'
              AND year = ?
              AND month = ?
              AND day = ?
        """, (year, month, day)).fetchone()

        if row is None:
            return None

        row_id = row["id"]
        return row_id

    def get_week_id(self, year: int, week: int) -> int:
        row = self.db_connection.connection.execute("""
            SELECT id FROM periods
            WHERE period_type = 'week'
              AND year = ?
              AND week = ?
        """, (year, week)).fetchone()

        if row is None:
            return None

        row_id = row["id"]
        return row_id

    def get_month_id(self, year: int, month: int) -> int:
        row = self.db_connection.connection.execute("""
            SELECT id FROM periods
            WHERE period_type = 'month'
              AND year = ?
              AND month = ?
        """, (year, month)).fetchone()

        if row is None:
            return None

        row_id = row["id"]
        return row_id

    def get_quarter_id(self, year: int, quarter: int) -> int | None:
        row = self.db_connection.connection.execute("""
            SELECT id FROM periods
            WHERE period_type = 'quarter'
              AND year = ?
              AND quarter = ?
        """, (year, quarter)).fetchone()

        if row is None:
            return None

        row_id = row["id"]
        return row_id

    def get_year_id(self, year: int) -> int:
        row = self.db_connection.connection.execute("""
            SELECT id FROM periods
            WHERE period_type = 'year'
              AND year = ?
        """, (year,)).fetchone()

        if row is None:
            return None

        row_id = row["id"]
        return row_id

    def get_all_period_ids_for_date(self, epoch_ms: int, zoneinfo: ZoneInfo) -> PeriodIds:

        zt = ZonedTime(epoch_ms, zoneinfo=zoneinfo).logical_day_start()
        year = zt.year
        month = zt.month
        day = zt.day
        week = zt.datetime.isocalendar()[1]
        quarter = ((month - 1) // 3) + 1

        return PeriodIds(
            day_id=self.get_day_id(year, month, day),
            week_id=self.get_week_id(year, week),
            month_id=self.get_month_id(year, month),
            quarter_id=self.get_quarter_id(year, quarter),
            year_id=self.get_year_id(year),
        )

    def get_all_period_ids_for_period_type(self, period_type : str) -> PeriodIds:
        rows = self.db_connection.connection.execute("""
                    SELECT * FROM periods
                    WHERE period_type = ?
                """, (period_type,)).fetchall()
        if rows is None:
            return None
        return [PeriodDto.from_row(r) for r in rows]

    def add_dto(self, date_dto : PeriodDto):
        self.db_connection.cursor.execute(
            f"""INSERT INTO {self.table_name} (
                year, 
                month, 
                day,
                week,
                weekday_int,
                quarter,
                is_week_start,
                is_month_start,
                is_quarter_start,
                is_year_start,
                period_type,
                year_id,
                quarter_id,
                month_id,
                week_id
                ) VALUES(?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)"""
            , (date_dto.year,
               date_dto.month,
               date_dto.day,
               int(date_dto.week),
               int(date_dto.weekday_int),
               date_dto.quarter,
               date_dto.is_week_start,
               date_dto.is_month_start,
               date_dto.is_quarter_start,
               date_dto.is_year_start,
               date_dto.period_type,
               date_dto.year_id,
               date_dto.quarter_id,
               date_dto.month_id,
               date_dto.week_id
               ))
        date_dto.id = self.db_connection.cursor.lastrowid

    def add_logical_date_dto(self, date : PeriodDto):
        if not self.contains_logical_date(date):
            self.db_connection.cursor.execute(f"INSERT INTO {self.table_name} (year, month, day) VALUES(?, ?, ?)", (date.year, date.month, date.day))
            if isinstance(date, PeriodDto):
                date.id = self.db_connection.cursor.lastrowid

    def add_logical_date(self, date : datetime):
        if not self.contains_logical_date(date):
            self.db_connection.cursor.execute(f"INSERT INTO {self.table_name} (year, month, day) VALUES(?, ?, ?)", (date.year, date.month, date.day))

    def append(self, dates : List[PeriodDto]):
        for date in dates:
            self.add_logical_date_dto(date)

    def list_all(self) -> List[PeriodDto]:
        rows = self.db_connection.connection.execute(
            f"SELECT * FROM {self.table_name}"
        ).fetchall()
        entries = []
        for r in rows:
            entries.append(PeriodDto.from_row(r))
        return entries if rows else None

    def list_all_utc_time(self) -> List[ZonedTime]:
        rows = self.db_connection.connection.execute(
            f"SELECT * FROM {self.table_name}"
        ).fetchall()
        entries = []
        for r in rows:
            entries.append(PeriodDto.from_row(r))
        return entries if rows else None

    def get_logical_date_id(self, date : datetime) -> int:
        if not self.contains_logical_date(date):
            self.add_logical_date(date)
        row = self.db_connection.cursor.execute(
            f"SELECT id FROM {self.table_name} WHERE year = ? AND month = ? AND day = ?",
            (date.year, date.month, date.day)
        ).fetchone()
        if row is None:
            raise ValueError("Date not found")
        date_id = row[0]
        return date_id

    def get_logical_date_dto(self, date : datetime) -> int:
        row = self.db_connection.cursor.execute(
            f"SELECT * FROM {self.table_name} WHERE year = ? AND month = ? AND day = ?",
            (date.year, date.month, date.day)
        ).fetchone()
        if row is None:
            return None
        return PeriodDto.from_row(row)

    def update_is_period_start(self, date : PeriodDto, period_type:str):
        if not period_type in ["week", "month", "quarter", "year"]:
            raise ValueError("Period type not supported")
        date_contained = self.table_contains_date(date)
        if not date_contained:
            self.add_logical_date_dto(date)
        field = "is_"+period_type+"_start"
        self.db_connection.cursor.execute( f"UPDATE {self.table_name} SET {field} = 1 WHERE year = ? AND month = ? AND day = ?", (date.year, date.month, date.day) )

    def get_dates_by_period(self, period_type : str):
        if not period_type in ["day", "week", "month", "quarter", "year"]:
            raise ValueError("Period type not supported")
        if period_type == "day":
            rows = self.db_connection.cursor.execute(
                f"SELECT * FROM {self.table_name}"
            ).fetchall()
            if rows is None: raise ValueError("Date not found")
            entries = []
            for r in rows:
                entries.append(PeriodDto.from_row(r))
            return entries
        else:
            field_name = f"is_{period_type}_start"
            rows = self.db_connection.cursor.execute(
                f"SELECT * FROM {self.table_name} WHERE {field_name} = 1"
            ).fetchall()
            if rows is None: raise ValueError("Date not found")
            entries = []
            for r in rows:
                entries.append(PeriodDto.from_row(r))
            return entries

    def table_contains_date(self, date):
        logical_date = self.get_logical_date_dto(date)
        if not logical_date:
            return False
        else:
            return True

    def table_contains_period_date(self, period_type, date):
        period_id = self.get_period_id(period_type, date)
        if not period_id:
            return False
        else:
            return True

    def get_period_id(self, period_type, dt):
        dto = self.get_period_dto(period_type, dt)
        if dto is None:
            return None
        return dto.id

    def get_period_dto(self, period_type, dt):
        ut = ZonedTime(dt)
        period_start_date = ut.get_period_start_date(period_type)
        row = self.db_connection.cursor.execute(
            f"SELECT * FROM {self.table_name} WHERE year = ? AND month = ? AND day = ? AND period_type = ?",
            (period_start_date.year, period_start_date.month, period_start_date.day, period_type)
        ).fetchone()
        if row is None:
            return None
        dto = PeriodDto.from_row(row)
        return dto

    def delete_all(self) -> None:
        self.db_connection.cursor.execute("DELETE FROM periods")

