from dataclasses import dataclass

from kworcs.domain.stateful_services.SystemServiceCallStateManager import SystemServiceCallStateManager


@dataclass(frozen=True)
class ResetServiceCalledFlags:
    misc_state_manager : SystemServiceCallStateManager
    def execute(self):
        self.misc_state_manager.reset()