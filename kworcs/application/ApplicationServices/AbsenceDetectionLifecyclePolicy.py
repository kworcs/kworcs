from dataclasses import dataclass
from kworcs.domain.stateful_services.AbsenceDetectionService import AbsenceDetectionService

@dataclass
class AbsenceDetectionLifecyclePolicy:
    ads: AbsenceDetectionService
    def on_start_selected_task(self):
        #self.ads.start()
        pass
    def on_end_task_timebox(self):
        #self.ads.stop()
        pass
    def on_absent(self):
        pass # nothing to change, it is already running
    def on_resume_from_absent(self):
        pass  # nothing to change, it is already running
    def on_complete_task(self):
        #self.ads.stop()
        pass