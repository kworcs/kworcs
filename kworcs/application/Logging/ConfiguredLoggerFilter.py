import logging
from operator import truediv

from kworcs.application.Logging.LogCategories import LogCategory
from kworcs.application.Logging.LogConfig import LogConfig


class ConfiguredLoggerFilter(logging.Filter):

    def __init__(self, log_config: LogConfig):
        super().__init__()
        self.log_config = log_config

    def filter(self, record: logging.LogRecord) -> bool:
        if self.log_config.active_profiles.__contains__("all"):
            return True

        category = getattr(
            record,
            "log_category",
            LogCategory.GENERAL,
        )

        if isinstance(category, str):
            category = LogCategory(category)

        return self.log_config.is_enabled(
            record.name,
            record.levelno,
            category,
        )
