class DurationFormatter:

    @staticmethod
    def format_milliseconds(duration_ms: int) -> str:
        total_seconds = duration_ms // 1000

        hours, remainder = divmod(total_seconds, 3600)
        minutes, seconds = divmod(remainder, 60)

        return f"{hours}h {minutes}m {seconds}s"

    @staticmethod
    def format_seconds(duration_seconds: int) -> str:
        total_seconds = duration_seconds

        hours, remainder = divmod(total_seconds, 3600)
        minutes, seconds = divmod(remainder, 60)

        return f"{hours}h {minutes}m {seconds}s"