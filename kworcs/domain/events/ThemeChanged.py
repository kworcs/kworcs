from dataclasses import dataclass
from typing import Any

from kworcs.application.dto.ChartThemeColours import ChartThemeColours


@dataclass
class ThemeChanged:
    theme_name: str
    theme_cols: ChartThemeColours
