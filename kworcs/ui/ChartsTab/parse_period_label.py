from datetime import datetime


def parse_period_label(label: str, granularity: str) -> datetime:

    match granularity:
        case "day":
            return datetime.strptime(label, "%Y-%m-%d")

        case "week":
            # ISO week: Monday of that week
            return datetime.strptime(label + "-1", "%G-W%V-%u")

        case "month":
            return datetime.strptime(label, "%Y-%m")

        case "quarter":
            year, quarter = label.split("-Q")
            month = (int(quarter) - 1) * 3 + 1
            return datetime(int(year), month, 1)

        case "year":
            return datetime.strptime(label, "%Y")

        case _:
            raise ValueError(f"Unsupported granularity: {granularity}")