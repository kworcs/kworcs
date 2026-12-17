from dataclasses import dataclass
from typing import ClassVar

from kworcs.infrastructure.database.repositories.Repository import Repository

@dataclass
class TimezoneRepo(Repository):
    table_name: ClassVar[str] = "timezones"
    def __post_init__(self):
        if self.get_row_count() == 0:
            from zoneinfo import available_timezones
            time_zones = sorted(available_timezones())
            for name in time_zones:
                self.execute(
                    """
                    INSERT INTO timezones (name)
                    VALUES (?)
                    """,
                    (name,),
                )
