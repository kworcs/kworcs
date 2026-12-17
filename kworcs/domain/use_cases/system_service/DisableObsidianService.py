from dataclasses import dataclass
from kworcs.infrastructure.database.repositories.AppStateRepo import AppStateRepo

@dataclass(frozen=True)
class DisableObsidianService:
    app_state_repo : AppStateRepo
    def execute(self):
        self.app_state_repo.set_obsidian_service_active(False)