from dataclasses import dataclass

@dataclass(frozen=True)
class AppDimensionsChanged:
    window_size_width : int
    window_size_height : int
    window_x_pos : int
    window_y_pos : int