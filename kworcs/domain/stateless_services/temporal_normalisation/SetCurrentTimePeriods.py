from dataclasses import dataclass

from kworcs.domain.Util.ZonedTime import ZonedTime
from kworcs.domain.use_cases.domain.TimezoneMgr import TimezoneMgr
from kworcs.infrastructure.config.AppConfig import AppConfig
from kworcs.infrastructure.database.repositories.AppStateRepo import AppStateRepo
from kworcs.infrastructure.database.repositories.PeriodRepo import PeriodRepo

@dataclass(frozen=True)
class SetCurrentTimePeriods:
    period_repo: PeriodRepo
    app_state_repo : AppStateRepo
    app_config : AppConfig
    timezone_mgr : TimezoneMgr

    def execute(self):
        timezone_dto = self.timezone_mgr.get_configured_timezone_dto()
        zoneinfo = self.timezone_mgr.get_configured_zoneinfo()
        now = ZonedTime(zoneinfo=zoneinfo)
        period_ids = self.period_repo.get_all_period_ids_for_date(now, zoneinfo)
        self.app_state_repo.set_current_period_ids(period_ids)
