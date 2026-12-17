from kworcs.application.Logging.KLogger import KLogger
from kworcs.application.Logging.LogCategories import LogCategory
from kworcs.domain.fsm.FsmEvents import CompleteCurrentAndStartSelectedTaskRequested, TimeboxExpiredRequested, \
    EndTaskTimeboxRequested, CompleteCurrentTaskRequested, AbsentRequested, ResumeFromAbsentRequested, \
    StartSelectedTaskRequested, StartSelectedScheduleTimeboxRequested
import logging
from transitions import State
from transitions.extensions import GraphMachine
from kworcs.domain.stateful_services.TimeboxManager import TimeboxManager

from kworcs.infrastructure.database.repositories.AppStateRepo import AppStateRepo
from kworcs.infrastructure.database.repositories.DomainRepo import DomainRepo
from kworcs.infrastructure.database.repositories.TaskRepo import TaskRepo
from kworcs.infrastructure.events.EventBus import EventBus
from kworcs.application.Events.FSMStateChanged import FSMStateChanged


class TaskManagerFSM:
    def __init__(self,
                 timebox_manager : TimeboxManager,
                 event_bus : EventBus,
                 task_repo : TaskRepo,
                 projection_repo : DomainRepo,
                 app_state : AppStateRepo,
                 fsm_state=None,
                 ):
        #self.logger = logging.getLogger(__name__)
        self.logger = KLogger(
            logging.getLogger(__name__)
        )
        self.state = "IDLE"
        self.timebox_manager = timebox_manager
        self.event_bus = event_bus
        self.state = fsm_state
        self.app_state = app_state
        self._ui_state_listener = None
        self.task_repo = task_repo
        self.projection_repo = projection_repo

        self.graph_machine = GraphMachine(
            model=self,
            states=[
                State(name='IDLE'),
                State(name='RUNNING'),
                State(name='ABSENT'),
            ],
            transitions=[

{"trigger": "start_selected_timebox",
 "source": "*", "dest": "RUNNING", "after": "on_start_selected_task"},

{"trigger": "end_current_timebox_and_start_selected",
 "source": "*", "dest": "RUNNING", "after": "on_complete_current_and_start_selected_task"},

{"trigger": "end_timebox",
 "source": "*", "dest": "IDLE", "after": "on_end_task_timebox"},

{"trigger": "complete_current_task",
 "source": "*", "dest": "IDLE", "after": "on_complete_current_task"},

{"trigger": "absent",
 "source": "*", "dest": "ABSENT", "after": "on_absent"},

{"trigger": "present",
 "source": "*", "dest": "RUNNING", "after": "on_resume_from_absent"},

            ],
            initial="IDLE",
            auto_transitions=False,
            send_event=True,
            after_state_change = "_after_state_change"
        )

    def on_start_selected_task(self, event): self.event_bus.publish(StartSelectedTaskRequested())
    #def on_start_selected_schedule_timebox(self, event): self.event_bus.publish(StartSelectedScheduleTimeboxRequested())
    def on_complete_current_and_start_selected_task(self, event): self.event_bus.publish(CompleteCurrentAndStartSelectedTaskRequested())
    def on_timebox_expired(self, event): self.event_bus.publish(TimeboxExpiredRequested())
    def on_end_task_timebox(self, event): self.event_bus.publish(EndTaskTimeboxRequested())
    def on_complete_current_task(self, event): self.event_bus.publish(CompleteCurrentTaskRequested())
    def on_absent(self, event): self.event_bus.publish(AbsentRequested())
    def on_resume_from_absent(self, event): self.event_bus.publish(ResumeFromAbsentRequested())

    # -------------------------------
    # State change events
    # -------------------------------

    def _notify_state_change(self, event):
        if self._ui_state_listener: self._ui_state_listener(self.state)

    def _after_state_change(self, event):
        # self.logger.info(
        #     "TRANSITION %s -> %s (%s)",
        #     event.transition.source,
        #     event.transition.dest,
        #     event.event.name
        # )

        if event.transition.source in ["ABSENT"] or event.transition.dest in ["ABSENT"]:
            self.logger.debug(
                LogCategory.STATE,
                "%s (%s)",
                event.transition.dest,
                event.event.name,
            )
        else:
            self.logger.info(
                LogCategory.STATE,
                "%s (%s)",
                event.transition.dest,
                event.event.name,
            )

        task_id = self.timebox_manager.get_active_task()
        task_name = self.task_repo.get_task_name(task_id)
        time_entry_id = self.timebox_manager.time_entry_id

        self.timebox_manager.save(
            active_task_id=task_id,
            time_entry_id=time_entry_id,
        )

        projection_nodepath = self.projection_repo.get_node_path(
            self.app_state.get_selected_domain_id(),
            join_str = " / "
        )


        task_path = self.task_repo.get_node_path(task_id, join_str =" / ")
        self.event_bus.publish(
            FSMStateChanged(
                event.transition.source,
                event.transition.dest,
                task_id,
                task_name,
                f"{projection_nodepath} / {task_path}"
            )
        )