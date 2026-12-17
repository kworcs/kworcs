from dataclasses import dataclass

from kworcs.domain.events.HeartbeatEvent import HeartbeatEvent
from kworcs.domain.use_case_facades.UseCases import UseCases
from kworcs.infrastructure.events.dispatcher.InvocationDispatcher import InvocationDispatcher


@dataclass
class TemporalEventHandler:
    use_cases : UseCases
    dispatcher : InvocationDispatcher

    def on_set_active_timebox_last_seen_pulse(self, event: HeartbeatEvent):
        self.use_cases.set_last_seen_pulse()
