from dataclasses import dataclass
from kworcs.infrastructure.events.EventBus import EventBus
from kworcs.infrastructure.database.dto.periods import AvailablePeriods
from kworcs.application.Events.DatePeriodsUpdated import DatePeriodsUpdated

@dataclass(frozen=True)
class DatePeriodsUpdatedPublisher:
    event_bus: EventBus
    def publish(self, available_periods : AvailablePeriods):
        self.event_bus.publish(
            DatePeriodsUpdated(available_periods)
        )