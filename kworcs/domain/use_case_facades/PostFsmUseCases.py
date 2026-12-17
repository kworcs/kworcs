from kworcs.domain.fsm.FsmEvents import StartSelectedTaskRequested, CompleteCurrentAndStartSelectedTaskRequested, \
    EndTaskTimeboxRequested, CompleteCurrentTaskRequested, AbsentRequested, ResumeFromAbsentRequested
from kworcs.domain.use_case_facades.UseCaseExecutor import UseCaseExecutor
from kworcs.domain.use_cases.post_fsm.Absent import Absent
from kworcs.domain.use_cases.post_fsm.CompleteCurrentTask import CompleteCurrentTask
from kworcs.domain.use_cases.post_fsm.EndCurrentTimeboxAndStartSelectedTimebox import EndCurrentTimeboxAndStartSelectedTimebox
from kworcs.domain.use_cases.post_fsm.EndTimebox import EndTimebox
from kworcs.domain.use_cases.post_fsm.ResumeFromAbsent import ResumeFromAbsent
from kworcs.domain.use_cases.post_fsm.StartSelectedTask import StartSelectedTask


class PostFsmUseCases:
    def __init__(self, executor: UseCaseExecutor):
        self._executor = executor
    def start_selected_timebox(self, event=None): self._executor.execute(StartSelectedTask); return self
    def end_timebox(self, event=None): self._executor.execute(EndTimebox, event=event); return self
    def absent(self, event=None): self._executor.execute(Absent, event=event); return self
    def present(self): return self.resume_from_absent()
    def resume_from_absent(self, event=None): self._executor.execute(ResumeFromAbsent, event=event); return self
    def complete_current_task(self, event=None): self._executor.execute(CompleteCurrentTask, event=event); return self
    def end_current_timebox_and_start_selected(self, event=None): self._executor.execute(EndCurrentTimeboxAndStartSelectedTimebox, event=event); return self

    # FSM event handlers

    def handle_start_selected_timebox_requested(self, event : StartSelectedTaskRequested):
        self.start_selected_timebox(event)
    def handle_end_current_and_start_selected_timebox_requested(self, event : CompleteCurrentAndStartSelectedTaskRequested):
        self.end_current_timebox_and_start_selected(event)
    def handle_end_timebox_requested(self, event : EndTaskTimeboxRequested):
        self.end_timebox(event)
    def handle_complete_current_task_requested(self, event : CompleteCurrentTaskRequested):
        self.complete_current_task(event)
    def handle_absent_requested(self, event : AbsentRequested):
        self.absent(event)
    def handle_resume_from_absent_requested(self, event : ResumeFromAbsentRequested):
        self.resume_from_absent(event)


    