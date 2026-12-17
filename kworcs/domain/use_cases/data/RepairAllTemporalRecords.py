from dataclasses import dataclass

from kworcs.domain.stateless_services.temporal_normalisation.ResetTemporalNormalisationPeriodsAndMetrics import \
    ResetTemporalNormalisationPeriodsAndMetrics
from kworcs.infrastructure.database.repositories.SessionRepo import SessionRepo
from kworcs.infrastructure.database.repositories.TimeEntryRepo import TimeEntryRepo
from kworcs.infrastructure.database.repositories.TimeboxRepo import TimeboxRepo
from kworcs.infrastructure.database.repositories.AbsenceRepo import AbsenceRepo


@dataclass(frozen=True)
class RepairAllTemporalRecords:
    time_entry_repo : TimeEntryRepo
    timebox_repo : TimeboxRepo
    session_repo : SessionRepo
    absences_repo : AbsenceRepo
    reset_temporal_normalisation : ResetTemporalNormalisationPeriodsAndMetrics

    def execute(self):
        changed = False
        changed |= self.time_entry_repo.repair_all_temporal_records()
        changed |= self.timebox_repo.repair_all_temporal_records()
        changed |= self.session_repo.repair_all_temporal_records()
        changed |= self.absences_repo.repair_all_temporal_records()
        if changed:
            self.reset_temporal_normalisation.execute()