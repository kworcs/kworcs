from dataclasses import dataclass
from zoneinfo import ZoneInfo

from kworcs.infrastructure.database.repositories.TimezoneRepo import TimezoneRepo

@dataclass
class TimezoneDto:
    id: int
    name: str
    zoneinfo: ZoneInfo

@dataclass
class TimezoneMgr:
    timezone_repo: TimezoneRepo

    def __post_init__(self):
        self._cache = {}
        self.selected_timezone_id = None
        self.selected_timezone_name = None
        self.selected_timezone_zoneinfo = None

    def get_zoneinfo_by_name(self, timezone_name: str) -> ZoneInfo:
        timezone_id = self.get_timezone_id_by_name(timezone_name)
        if timezone_id not in self._cache:
            name = self.timezone_repo.get_scalar_where_id("name", timezone_id)
            self._cache[timezone_id] = ZoneInfo(name)

        return self._cache[timezone_id]

    def get_zoneinfo_by_id(self, timezone_id: int) -> ZoneInfo:
        if timezone_id not in self._cache:
            name = self.timezone_repo.get_scalar_where_id("name", timezone_id)
            self._cache[timezone_id] = ZoneInfo(name)

        return self._cache[timezone_id]

    def get_timezone_name_by_id(self, timezone_id: int) -> str:
        return self.timezone_repo.get_scalar_where_id("name", timezone_id)

    def get_timezone_id_by_name(self, timezone_name: str) -> str:
        return self.timezone_repo.get_scalar_where(
            "id",
            "name",
            timezone_name
        )

    def set_configured_timezone_by_name(self, timezone_name):
        self.selected_timezone_name = timezone_name
        self.selected_timezone_id = self.timezone_repo.get_scalar_where(
            "id",
            "name",
            timezone_name
        )
        self.selected_timezone_zoneinfo = self.get_zoneinfo_by_id(self.selected_timezone_id)

    def get_configured_zoneinfo(self) -> ZoneInfo:
        if self.selected_timezone_zoneinfo is None:
            raise ValueError("Selected_timezone_zoneinfo is not configured")
        return self.selected_timezone_zoneinfo

    def get_configured_timezone_id(self) -> ZoneInfo:
        if self.selected_timezone_id is None:
            raise ValueError("selected_timezone_id is not configured")
        return self.selected_timezone_id

    def get_configured_timezone_name(self) -> ZoneInfo:
        if self.selected_timezone_name is None:
            raise ValueError("selected_timezone_name is not configured")
        return self.selected_timezone_name

    def get_configured_timezone_dto(self) -> TimezoneDto:
        return TimezoneDto(
            self.get_configured_timezone_id(),
            self.get_configured_timezone_name(),
            self.get_configured_zoneinfo(),
        )