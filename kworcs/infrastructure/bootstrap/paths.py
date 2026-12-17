# from pathlib import Path
# import os
#
# APP_NAME = "VelocityTools"
#
#
# def get_xdg_state_home() -> Path:
#     """
#     Return XDG_STATE_HOME or its fallback.
#     """
#     value = os.environ.get("XDG_STATE_HOME")
#     if value is not None:
#         return Path(value)
#     return Path.home() / ".local" / "state"
#
# def get_dev_state_dir() -> Path:
#     """
#     Return the per-user dev state directory.
#     """
#     return get_xdg_state_home() / APP_NAME
#
# def ensure_dir(path: Path) -> Path:
#     path.mkdir(parents=True, exist_ok=True)
#     return path
