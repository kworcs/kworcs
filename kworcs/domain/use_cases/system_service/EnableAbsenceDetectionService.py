from dataclasses import dataclass
from kworcs.infrastructure.database.repositories.AppStateRepo import AppStateRepo

@dataclass(frozen=True)
class EnableAbsenceDetectionService:
    app_state_repo : AppStateRepo
    def execute(self):
        self.app_state_repo.set_absence_detection_service_active(True)