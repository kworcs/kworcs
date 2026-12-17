from dataclasses import dataclass


@dataclass(frozen=True)
class GenerateException:
    def execute(self):
        raise RuntimeError(
            "This is a deliberately generated test exception."
        )