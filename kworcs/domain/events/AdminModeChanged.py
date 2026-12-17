from dataclasses import dataclass


@dataclass
class AdminModeChanged:
    admin_mode : bool