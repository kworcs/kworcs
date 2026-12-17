from dataclasses import dataclass

from kworcs.infrastructure.database.dto.periods import AvailablePeriods
from kworcs.infrastructure.database.repositories.AppStateRepo import AppStateRepo
from kworcs.infrastructure.database.repositories.DayBoundedTimeEntryRepo import DayBoundedTimeEntryRepo
from kworcs.infrastructure.database.repositories.DayBoundedTimeboxRepo import DayBoundedTimeboxRepo
from kworcs.infrastructure.database.repositories.MetricsRepo import MetricsRepo
from kworcs.infrastructure.database.repositories.PeriodRepo import PeriodRepo


@dataclass(frozen=True)
class ResetTemporalNormalisationPeriodsAndMetrics:
    app_state_repo: AppStateRepo
    metrics_repo : MetricsRepo
    period_repo: PeriodRepo
    dbTB : DayBoundedTimeboxRepo
    dbTE : DayBoundedTimeEntryRepo

    def execute(self) -> AvailablePeriods:
        self.app_state_repo.set_checkpoint_timebox_temporal_normalisation_processed(0)
        self.metrics_repo.delete_all()
        self.dbTB.delete_all()
        self.dbTE.delete_all()
        #self.period_repo.delete_all()