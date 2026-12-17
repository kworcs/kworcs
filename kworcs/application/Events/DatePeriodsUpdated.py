from dataclasses import dataclass
from kworcs.infrastructure.database.dto.periods import AvailablePeriods

@dataclass(frozen=True)
class DatePeriodsUpdated:
    available_periods : AvailablePeriods