import dataclasses

@dataclasses.dataclass
class SystemServiceCallStateManager:
    obsidian_service_called : bool
    system_notification_service_called: bool
    absence_detection_service_called : bool
    absence_detection_service_ended : bool

    def __init__(self):
        self.reset()

    def reset(self):
        self.obsidian_service_called = False
        self.system_notification_service_called = False
        self.absence_detection_service_called = False
        self.absence_detection_service_ended = False