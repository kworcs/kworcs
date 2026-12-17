from dataclasses import dataclass


@dataclass
class ErrorEvent:
    title: str
    message: str
    exception: Exception | None = None
    traceback: str | None = None

    
# from dataclasses import dataclass
#
# @dataclass(frozen=True)
# class ErrorEvent:
#     title : str
#     message : str