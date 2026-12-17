from dataclasses import dataclass

from kworcs.domain.stateful_services.SystemServiceCallStateManager import SystemServiceCallStateManager


@dataclass(frozen=True)
class ResetSystemServiceCallStateManager:
    system_service_call_state_manager : SystemServiceCallStateManager
    def execute(self):
        self.system_service_call_state_manager.reset()
