import logging

from kworcs.application.Logging.LogCategories import LogCategory


class KLogger:

    def __init__(self, logger: logging.Logger):
        self._logger = logger

    def debug(
        self,
        category: LogCategory,
        message: str,
        *args,
    ):
        self._logger.debug(
            message,
            *args,
            extra={"log_category": category},
        )

    def info(
        self,
        category: LogCategory,
        message: str,
        *args,
    ):
        self._logger.info(
            message,
            *args,
            extra={"log_category": category},
        )

    def warning(
        self,
        category: LogCategory,
        message: str,
        *args,
    ):
        self._logger.warning(
            message,
            *args,
            extra={"log_category": category},
        )

    def error(
        self,
        category: LogCategory,
        message: str,
        *args,
    ):
        self._logger.error(
            message,
            *args,
            extra={"log_category": category},
        )

    def critical(
        self,
        category: LogCategory,
        message: str,
        *args,
    ):
        self._logger.critical(
            message,
            *args,
            extra={"log_category": category},
        )

    def exception(
        self,
        category: LogCategory,
        message: str,
        *args,
    ):
        self._logger.exception(
            message,
            *args,
            extra={"log_category": category},
        )