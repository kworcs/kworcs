import logging
import os
from datetime import datetime
from pathlib import Path
from typing import List
from types import SimpleNamespace

from kworcs.application.ApplicationServices.SessionMgr import SessionMgr
from kworcs.application.ApplicationServices.EnvironmentPaths import EnvironmentPaths
from kworcs.application.Events.event_registry.EventRegistry import EventRegistry
from kworcs.infrastructure.database.repositories.Repository import Repository
from kworcs.infrastructure.events.EventBus import EventBus
from kworcs.application.Events.AppDimensionsChanged import AppDimensionsChanged
from kworcs.application.Events.TaskSelectionChanged import TaskSelectionChanged
from kworcs.application.Events.TaskHierarchyChanged import TaskHierarchyChanged
from kworcs.domain.Util.ZonedTime import ZonedTime
from kworcs.domain.entities.Clock import FakeClock
from kworcs.domain.use_case_facades.AppQuery import AppQuery
from kworcs.domain.use_case_facades.UseCases import UseCases
from kworcs.domain.use_case_facades.PostFsmUseCases import PostFsmUseCases
from kworcs.domain.Util.utc_datetime import utc_datetime
from kworcs.infrastructure.bootstrap.AppFactory import AppFactory
from kworcs.infrastructure.filesystem.FileHash import sha256_file
from kworcs.test_data.test_data import create_dataset_ABC123, create_dataset_KB_ABC123


class Scenario:
    ctx : SimpleNamespace
    app_query: AppQuery
    use_cases : UseCases
    event_bus : EventBus
    post_fsm_use_cases : PostFsmUseCases

    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.ctx = SimpleNamespace()
        self.ctx.ABC123 = SimpleNamespace()
        self.app_query = None
        self.use_cases = None
        self.event_bus = None
        self.reset_events_called()
        self.document_states: dict[tuple[str, str, str], str] = {}

    def reset_events_called(self):
        self.ctx.on_set_dimensions_called=False
        self.ctx.on_task_selection_changed_called=False
        self.ctx.on_wip_queue_names_changed_called=False
        self.ctx.on_schedule_selection_changed_called=False
        self.ctx.on_update_task_hierarchy_called=False
        self.ctx.on_refresh_schedule_lists_called=False
        return self

    def with_test_app(self):
        # In test mode we do not create or start TemporalEventScheduler thread or InvocationDispatcher objects
        test_clock = FakeClock()

        env = AppFactory.resolve_environment("--test")
        environment_paths = EnvironmentPaths(env)
        print (environment_paths._application_data_dir)
        app_config = AppFactory.get_app_config(env, environment_paths)
        log_config = AppFactory.get_log_config(env, environment_paths)
        self.container = AppFactory.initialise_di_container(app_config, log_config, env, environment_paths, initialise_empty_db=True, clock=test_clock)

        event_bus = self.container.resolve(EventBus)
        post_fsm_use_cases = self.container.resolve(PostFsmUseCases)
        #post_fsm_use_cases.register_event_subscriptions(event_bus)
        EventRegistry.register_fsm_events(event_bus, post_fsm_use_cases)

        self.event_bus = event_bus
        self.app_query = self.container.resolve(AppQuery)
        self.use_cases = self.container.resolve(UseCases)
        self.post_fsm_use_cases = post_fsm_use_cases
        self.ctx.clock = test_clock
        self.register_scenario_as_domain_data_event_listener()

        return self

    def __getattr__(self, name):
        if hasattr(self.use_cases, name):
            attr = getattr(self.use_cases, name)
            if callable(attr):
                def wrapper(*args, **kwargs):
                    attr(*args, **kwargs)
                    return self
                return wrapper
            return attr
        if hasattr(self.post_fsm_use_cases, name):
            attr = getattr(self.post_fsm_use_cases, name)
            if callable(attr):
                def wrapper(*args, **kwargs):
                    attr(*args, **kwargs)
                    return self
                return wrapper
            return attr
        if hasattr(self.app_query, name):
            return getattr(self.app_query, name)
        raise AttributeError(name)



    def append_workbook(self, task_name: str, text : str):
        log_path = self.app_query.log_path(task_name)
        self.append_to_file(log_path, text)
        return self

    def append_reference(self, task_name: str, text : str):
        reference_path = self.app_query.reference_path(
            self.get_selected_domain_id(),
            task_name
        )
        self.append_to_file(reference_path, text)
        return self

    def workbook_exists(self, task_name: str):
        return os.path.exists(
            self.log_path(
                task_name
            )
        )

    def reference_exists(self, task_name: str):
        return os.path.exists(
            self.reference_path(
                self.get_selected_domain_id(),
                task_name
            )
        )

    def workbook_does_not_exist(self, task_name: str):
        return not self.workbook_exists(task_name)

    def reference_does_not_exist(self, task_name: str):
        return not self.reference_exists(task_name)

    def workbook_sha256(self, task_name: str) -> str:
        if not self.workbook_exists(task_name): return None
        else:
            return sha256_file(
                self.log_path(task_name)
            )

    def reference_sha256(self, task_name: str) -> str:
        if not self.reference_exists(task_name): return None
        else:
            return sha256_file(
                self.reference_path(
                    self.get_selected_domain_id(),
                    task_name
                )
            )

    def set_workbook_state(self, label: str, task_name: str):
        self.document_states[(label, task_name, "workbook")] = \
            self.workbook_sha256(task_name)
        return self

    def set_reference_state(self, label: str, task_name: str):
        self.document_states[(label, task_name, "reference")] = \
            self.reference_sha256(task_name)
        return self

    def get_workbook_state(self, label: str, task_name: str):
        return self.document_states[(label, task_name, "workbook")]

    def get_reference_state(self, label: str, task_name: str):
        return self.document_states[(label, task_name, "reference")]

    def set_w_workbook(self, task_name): self.set_workbook_state("w", task_name); return self
    def set_x_workbook(self, task_name): self.set_workbook_state("x", task_name); return self
    def set_y_workbook(self, task_name): self.set_workbook_state("y", task_name); return self
    def set_z_workbook(self, task_name): self.set_workbook_state("z", task_name); return self

    def set_w_reference(self, task_name): self.set_reference_state("w", task_name); return self
    def set_x_reference(self, task_name): self.set_reference_state("x", task_name); return self
    def set_y_reference(self, task_name): self.set_reference_state("y", task_name); return self
    def set_z_reference(self, task_name): self.set_reference_state("z", task_name); return self

    def get_w_workbook(self, task_name): return self.get_workbook_state("w", task_name); return self
    def get_x_workbook(self, task_name): return self.get_workbook_state("x", task_name); return self
    def get_y_workbook(self, task_name): return self.get_workbook_state("y", task_name); return self
    def get_z_workbook(self, task_name): return self.get_workbook_state("z", task_name); return self

    def get_w_reference(self, task_name): return self.get_reference_state("w", task_name); return self
    def get_x_reference(self, task_name): return self.get_reference_state("x", task_name); return self
    def get_y_reference(self, task_name): return self.get_reference_state("y", task_name); return self
    def get_z_reference(self, task_name): return self.get_reference_state("z", task_name); return self

    def assert_reference_state_is_w(self, task_name):
        assert self.reference_sha256(task_name) == self.get_w_reference(task_name); return self
    def assert_reference_state_is_x(self, task_name):
        assert self.reference_sha256(task_name) == self.get_x_reference(task_name); return self
    def assert_reference_state_is_y(self, task_name):
        assert self.reference_sha256(task_name) == self.get_y_reference(task_name); return self
    def assert_reference_state_is_z(self, task_name):
        assert self.reference_sha256(task_name) == self.get_z_reference(task_name); return self

    def assert_workbook_state_is_w(self, task_name):
        assert self.workbook_sha256(task_name) == self.get_w_workbook(task_name); return self
    def assert_workbook_state_is_x(self, task_name):
        assert self.workbook_sha256(task_name) == self.get_x_workbook(task_name); return self
    def assert_workbook_state_is_y(self, task_name):
        assert self.workbook_sha256(task_name) == self.get_y_workbook(task_name); return self
    def assert_workbook_state_is_z(self, task_name):
        assert self.workbook_sha256(task_name) == self.get_z_workbook(task_name); return self
        
    def on_set_dimensions(self, event : AppDimensionsChanged): self.ctx.on_set_dimensions_called = True
    def handle_task_selection_changed(self, event: TaskSelectionChanged): self.ctx.on_task_selection_changed_called = True
    def handle_task_hierarchy_changed(self, event: TaskHierarchyChanged): self.ctx.on_update_task_hierarchy_called = True

    def clock_advance_minutes(self, minutes: int):
        self.ctx.clock.advance_minutes(minutes)
        return self

    def clock_advance_hours(self, hours: int):
        self.ctx.clock.advance_minutes(hours * 60)
        return self

    def clock_advance_seconds(self, seconds: int):
        self.ctx.clock.advance_seconds(seconds)
        return self

    def assert_time(self, time:datetime):
        assert self.ctx.clock.now() == time
        return self

    def assert_task_count(self, count:int):
        actual = self.app_query.get_task_count()
        assert count == actual
        return self

    def assert_knowledgebase_folder_count(self, count:int):
        actual = self.app_query.get_knowledgebase_folder_count()
        assert count == actual
        return self

    def assert_selected_kb_folder(self, expected:int):
        actual = self.app_query.get_selected_knowledgebase_folder()
        assert expected == actual
        return self

    def assert_previously_selected_kb_folder(self, expected:int):
        actual = self.app_query.get_previously_selected_knowledgebase_folder_id()
        assert expected == actual
        return self

    def assert_domain_count(self, count:int):
        actual = self.app_query.get_domain_count()
        assert count == actual
        return self

    def assert_sub_domain_count(self, domain_name, expected_count:int):
        domain_id = self.app_query.get_domain_id(domain_name)
        sub_domains = self.app_query.domain_repo.get_vector_where("id", "parent_id", domain_id)
        actual = len(sub_domains)
        assert expected_count == actual
        return self


    def assert_domain_task_count(self, domain:str, count:int):
        actual = self.app_query.get_domain_task_count(domain)
        assert count == actual
        return self

    def assert_selected_task(self, task_id):
        actual = self.app_query.get_selected_task()
        assert task_id == actual
        return self

    def assert_task_created_at(self, task_id, year, month, day, hour=0, minute=0, second=0):
        actual = self.app_query.get_task_created_at(task_id)
        expected = ZonedTime(utc_datetime(year, month, day, hour, minute, second)).epoch_ms
        assert expected == actual, f"actual == {actual} expected == {expected}"
        return self

    def assert_task_completed_at(self, task_id, year, month, day, hour=0, minute=0, second=0):
        actual = self.app_query.get_task_completed_at(task_id)
        actual_zt = ZonedTime(actual)
        expected_zt = ZonedTime(utc_datetime(year, month, day, hour, minute, second))
        expected = expected_zt.epoch_ms
        assert expected == actual, f"actual == {actual} expected == {expected}"
        return self

    def assert_time_entry_started_at(self, task_id, year, month, day, hour=0, minute=0, second=0):
        actual = self.app_query.get_time_entry_record_started_at(task_id)
        expected = ZonedTime(utc_datetime(year, month, day, hour, minute, second)).epoch_ms
        assert expected == actual, f"actual == {actual} expected == {expected}"
        return self

    def assert_time_entry_ended_at(self, task_id, year, month, day, hour=0, minute=0, second=0):
        actual = self.app_query.get_time_entry_record_ended_at(task_id)
        expected = ZonedTime(utc_datetime(year, month, day, hour, minute, second)).epoch_ms
        assert expected == actual, f"actual == {actual} expected == {expected}"
        return self

    def assert_timebox_started_at(self, task_id, year, month, day, hour=0, minute=0, second=0):
        actual = self.app_query.get_timebox_record_started_at(task_id)
        expected = ZonedTime(utc_datetime(year, month, day, hour, minute, second)).epoch_ms
        assert expected == actual, f"actual == {actual} expected == {expected}"
        return self

    def assert_timebox_ended_at(self, task_id, year, month, day, hour=0, minute=0, second=0):
        actual = self.app_query.get_timebox_record_ended_at(task_id)
        expected = ZonedTime(utc_datetime(year, month, day, hour, minute, second)).epoch_ms
        assert expected == actual, f"actual == {actual} expected == {expected}"
        return self

    def assert_day_boundary_time_entry_record_count(self, count):
        assert self.get_day_boundary_time_entry_record_count() == count
        return self

    # --- bootstrap ---

    def disable_system_services(self):
        self.disable_system_notification_service()
        self.disable_obsidian_service()
        self.disable_absence_detection_service()
        return self

    # --- domain setup ---

    def assert_projection_id(self, projection_name, projection_id):
        name = self.app_query.domain_repo.get_scalar_where_id("name", projection_id)
        assert name is not None
        assert name == projection_name

    def with_1_domain(self):
        self.use_cases.add_domain(None, "domain_1")
        self.ctx.domain_1_id = self.app_query.domain_repo.get_scalar_where("id", "name", "domain_1")

    def with_1_task(self):
        self.with_1_domain()
        self.use_cases.add_domain(None, "domain_1")
        self.ctx.domain_1_id = self.app_query.domain_repo.get_scalar_where("id", "name", "domain_1")
        self.assert_projection_id("domain_1", self.ctx.domain_1_id)
        self.use_cases.set_selected_domain(self.ctx.domain_1_id)
        self.use_cases.add_task("task 1", None, self.ctx.domain_1_id)
        self.ctx.task_1_id = self.app_query.get_task_id_from_task_name("task 1")
        return self


    def with_2_tasks(self):
        self.with_1_domain()
        self.use_cases.set_selected_domain(self.ctx.domain_1_id)
        self.use_cases.add_task("task 1", None, self.ctx.domain_1_id)
        self.ctx.task_1_id = self.app_query.get_task_id_from_task_name("task 1")
        self.use_cases.add_task("task 2", None, self.ctx.domain_1_id)
        self.ctx.task_1_id = self.app_query.get_task_id_from_task_name("task 2")
        return self

    def with_6_tasks(self):
        self.with_1_domain()
        self.use_cases.add_domain(None, "domain_1")
        self.ctx.domain_1_id = self.app_query.domain_repo.get_scalar_where("id", "name", "domain_1")
        self.use_cases.set_selected_domain(self.ctx.domain_1_id)
        self.use_cases.add_task("task 1", None, self.ctx.domain_1_id)
        self.ctx.task_1_id = self.app_query.get_task_id_from_task_name("task 1")

        self.use_cases.add_task("task 1a", self.ctx.task_1_id, self.ctx.domain_1_id)
        self.use_cases.add_task("task 1b", self.ctx.task_1_id, self.ctx.domain_1_id)
        self.use_cases.add_task("task 1c", self.ctx.task_1_id, self.ctx.domain_1_id)

        self.ctx.task_1a_id = self.app_query.get_task_id_from_task_name("task 1a")
        self.ctx.task_1b_id = self.app_query.get_task_id_from_task_name("task 1b")
        self.ctx.task_1c_id = self.app_query.get_task_id_from_task_name("task 1c")

        self.use_cases.add_task("task 2", None, self.ctx.domain_1_id)
        self.ctx.task_2_id = self.app_query.get_task_id_from_task_name("task 2")

        self.use_cases.add_task("task 2a", self.ctx.task_2_id, self.ctx.domain_1_id)
        self.use_cases.add_task("task 2b", self.ctx.task_2_id, self.ctx.domain_1_id)
        self.use_cases.add_task("task 2c", self.ctx.task_2_id, self.ctx.domain_1_id)

        self.ctx.task_2a_id = self.app_query.get_task_id_from_task_name("task 2a")
        self.ctx.task_2b_id = self.app_query.get_task_id_from_task_name("task 2b")
        self.ctx.task_2c_id = self.app_query.get_task_id_from_task_name("task 2c")

        return self



    def with_6_tasks_3_projections(self):
        # tasks
        self.use_cases.add_domain(None, "backlog")
        self.ctx.projection_backlog_id = self.app_query.domain_repo.get_scalar_where("id", "name", "backlog")
        self.use_cases.add_domain(None, "recent")
        self.ctx.projection_recent_id = self.app_query.domain_repo.get_scalar_where("id", "name", "recent")
        self.use_cases.add_domain(None, "done")
        self.ctx.projection_done_id = self.app_query.domain_repo.get_scalar_where("id", "name", "done")

        self.use_cases.add_task("Root", None, self.ctx.projection_backlog_id)  # 1
        self.use_cases.add_task("A", 1, self.ctx.projection_backlog_id)  # 2
        self.use_cases.add_task("A1", 2, self.ctx.projection_recent_id)  # 3
        self.use_cases.add_task("A2", 2, self.ctx.projection_done_id)  # 4
        self.use_cases.add_task("B", 1, self.ctx.projection_backlog_id)  # 5
        self.use_cases.add_task("B1", 5, self.ctx.projection_recent_id)  # 6
        self.use_cases.add_task("C", 1, self.ctx.projection_done_id)  # 7

        self.ctx.task_Root_id = self.app_query.get_task_id_from_task_name("Root")
        self.ctx.task_A_id = self.app_query.get_task_id_from_task_name("A")
        self.ctx.task_A1_id = self.app_query.get_task_id_from_task_name("A1")
        self.ctx.task_A2_id = self.app_query.get_task_id_from_task_name("A2")
        self.ctx.task_B_id = self.app_query.get_task_id_from_task_name("B")
        self.ctx.task_B1_id = self.app_query.get_task_id_from_task_name("B1")
        self.ctx.task_C_id = self.app_query.get_task_id_from_task_name("C")
        self.select_domain_id(self.ctx.projection_backlog_id)
        return self

    # --- actions ---

    def select_task(self, task_name):
        domain_id = self.app_query.app_state_repo.get_selected_domain_id()
        task_id = self.app_query.get_task_id_from_task_name(task_name)
        self.ctx.selected_task_id = task_id
        self.use_cases.set_selected_task(task_id, domain_id)
        return self

    def select_task_id(self, task_id):
        selected_domain_id = self.app_query.app_state_repo.get_selected_domain_id()
        self.ctx.selected_task_id = task_id
        self.use_cases.set_selected_task(task_id, selected_domain_id)
        return self

    def select_knowledgebase_folder_id(self, knowledgebase_folder_id):
        self.ctx.selected_knowledgebase_folder_id = knowledgebase_folder_id
        self.use_cases.set_selected_knowledgebase_folder(knowledgebase_folder_id)
        return self

    def assert_active_and_selected_task_is_task_1a(self):
        assert self.app_query.get_active_task_id() == self.ctx.task_1a_id
        assert self.app_query.get_active_task_name() == "task 1a"
        assert self.app_query.get_selected_task() == self.ctx.task_1a_id
        assert self.app_query.get_selected_task_name() == "task 1a"
        return self

    def assert_active_and_selected_task_is_None(self):
        assert self.app_query.get_active_task_id() is None
        assert self.app_query.get_active_task_name() is None
        assert self.app_query.get_selected_task() is None
        assert self.app_query.get_selected_task_name() is None
        return self

    def assert_fsm_state(self, state):
        assert self.app_query.get_fsm_state() == state
        return self

# ID IS MISSING FROM THESE QUERIES
    def assert_persisted_system_notification_service_active(self, value : bool):
        active = self.get_persisted_system_notification_service_active()
        assert active is value
        return self

    def assert_persisted_obsidian_service_active(self, value : bool):
        assert self.get_persisted_obsidian_service_active() is value
        return self

    def assert_persisted_absence_detection_service_active(self, value : bool):
        assert self.get_persisted_absence_detection_service_active() is value
        return self

    def assert_absence_detection_enabled_on_task(self, task_id : int, value : bool):
        assert self.get_absence_detection_enabled_on_task(task_id) is value
        return self

    def assert_task_id(self, name, value):
        assert self.app_query.get_task_id_from_task_name(name) == value
        return self

    def assert_knowledgebase_folder_id(self, name, value):
        assert self.app_query.get_knowledgebase_folder_id_from_name(name) == value
        return self

    def assert_parent_id(self, task_id, parent_id):
        assert self.app_query.get_task_parent_id(task_id) == parent_id
        return self

    def assert_task_parent_id(self, task_id, expected_parent_id):
        parent_id = self.app_query.task_repo.get_scalar_where_id("parent_id", task_id)
        assert parent_id == expected_parent_id
        return self

    def assert_task_domain_id(self, task_id, expected_domain_id):
        domain_id = self.app_query.task_repo.get_scalar_where_id("projection_id", task_id)
        assert domain_id == expected_domain_id
        return self

    def assert_domain_parent(self, domain_id, expected_parent_domain_id):
        parent_id = self.app_query.domain_repo.get_scalar_where_id("parent_id", domain_id)
        assert parent_id == expected_parent_domain_id
        return self

    def assert_knowledgebase_folder_logical_path(self, knowledgebase_folder_id: int, expected_logical_path: str):
        actual_logical_path = self.app_query.vault_path_service.knowledgebase_logicalpath(knowledgebase_folder_id)
        assert expected_logical_path == actual_logical_path
        return self

    def assert_knowledgebase_folder_parent_id(self, knowledgebase_folder_id, expected_knowledgebase_folder_parent_id):
        parent_id = self.app_query.knowledgebase_repo.get_scalar_where_id("parent_id", knowledgebase_folder_id)
        assert parent_id == expected_knowledgebase_folder_parent_id
        return self

    def register_scenario_as_domain_data_event_listener(self):
        self.event_bus.subscribe(AppDimensionsChanged, self.on_set_dimensions)
        self.event_bus.subscribe(TaskSelectionChanged, self.handle_task_selection_changed)
        self.event_bus.subscribe(TaskHierarchyChanged, self.handle_task_hierarchy_changed)
        return self

    def assert_timebox_record_count(self, count):
        actual = self.get_timebox_record_count()
        assert count == actual
        return self

    def assert_active_time_entry_record_id(self, id):
        actual = self.app_query.get_active_time_entry_record_id()
        if id is None:
            assert actual is None
        else:
            assert id == actual, f"actual: {actual} expected: {id}"
        return self

    def assert_dates_equal(self, date_from_id : datetime, date : datetime):
        assert date_from_id.year == date.year
        assert date_from_id.month == date.month
        assert date_from_id.day == date.day
        assert date_from_id.hour == date.hour
        assert date_from_id.minute == date.minute
        assert date_from_id.second == date.second
        return self

    def assert_get_day_boundary_time_entry_record_count(self, expected_count : int):
        actual = self.app_query.day_bounded_time_entry_repo.get_row_count()
        expected = expected_count
        assert expected == actual, f"actual == {actual} expected == {expected}"
        return self

    def assert_get_day_boundary_timeboxes_record_count(self, expected_count: int):
        actual = self.app_query.day_bounded_timebox_repo.get_row_count()
        expected = expected_count
        assert expected == actual, f"actual == {actual} expected == {expected}"
        return self

    def assert_temporal_processed_timebox_record_count(self, expected_count: int):
        actual = self.app_query.timebox_repo.get_TemporalNormalisation_processed_count()
        expected = expected_count
        assert expected == actual, f"actual == {actual} expected == {expected}"
        return self

    def assert_temporal_unprocessed_timebox_record_count(self, expected_count: int):
        actual = self.app_query.timebox_repo.get_TemporalNormalisation_unprocessed_count()
        expected = expected_count
        assert expected == actual, f"actual == {actual} expected == {expected}"
        return self

    def assert_dbtb_duration_minutes(self, dbtb_id, duration_minutes:int):
        actual = self.app_query.day_bounded_timebox_repo.get_dbtb_duration_ms(dbtb_id)
        expected = duration_minutes * 1000 * 60
        assert expected == actual, f"actual == {actual} expected == {expected}"
        return self

    def assert_dbtb_duration_seconds(self, dbtb_id, duration_seconds:int):
        actual = self.app_query.day_bounded_timebox_repo.get_dbtb_duration_ms(dbtb_id)
        expected = duration_seconds * 1000
        assert expected == actual, f"actual == {actual} expected == {expected}"
        return self

    def assert_dbtb_duration_seconds_with_absences(self, dbtb_id, duration_seconds):
        absence_ms = self.app_query.day_bounded_timebox_repo.get_dbtb_absence_ms(dbtb_id)
        duration_ms = self.app_query.day_bounded_timebox_repo.get_dbtb_duration_ms(dbtb_id)
        actual = absence_ms + duration_ms
        expected = duration_seconds * 1000
        assert expected == actual, f"actual == {actual} expected == {expected}"
        return self

    def assert_dbtb_duration_minutes_with_absences(self, dbtb_id, duration_minutes):
        absence_ms = self.app_query.day_bounded_timebox_repo.get_dbtb_absence_ms(dbtb_id)
        duration_ms = self.app_query.day_bounded_timebox_repo.get_dbtb_duration_ms(dbtb_id)
        actual = absence_ms + duration_ms
        expected = duration_minutes * 1000 * 60
        assert expected == actual, f"actual == {actual} expected == {expected}"
        return self

    def assert_dbtb_absence_duration_seconds(self, dbtb_id, duration_seconds):
        actual = self.app_query.day_bounded_timebox_repo.get_dbtb_absence_ms(dbtb_id)
        expected = duration_seconds * 1000
        assert expected == actual, f"actual == {actual} expected == {expected}"
        return self

    def assert_dbtb_absence_duration_minutes(self, dbtb_id, duration_minutes):
        actual = self.app_query.day_bounded_timebox_repo.get_dbtb_absence_ms(dbtb_id)
        expected = duration_minutes * 1000 * 60
        assert expected == actual, f"actual == {actual} expected == {expected}"
        return self

    def assert_daily_task_vector(self, dt: datetime, expected_vector: List[int]):
        task_vector = self.app_query.get_daily_task_vector(dt)
        assert len(expected_vector) == len(task_vector)
        assert expected_vector == task_vector, f"actual: {task_vector} expected_vector: {expected_vector}"

    def commit_db(self):
        self.use_cases.commit_db()
        return self

    def append_to_workbook(self, task_name : str, text : str):
        workbook_path = self.app_query.get_workbook_path(task_name)
        self.append_to_file(workbook_path, text)
        return self

    def append_to_journal(self, task_name : str, text : str):
        workbook_path = self.app_query.get_journal_path(task_name)
        self.append_to_file(workbook_path, text)
        return self

    def assert_document_contains_text_from_task_name(self, task_name, document, text):

        match document:
            case "Journal":
                task_fs_path = Path(self.app_query.get_journal_path(task_name))
            case "Workbook":
                task_fs_path = Path(self.app_query.get_workbook_path(task_name))
            case _: raise ValueError(
                f"Can only assert Journal or Workbook contains text, received {document!r}"
            )
        file_contents = task_fs_path.read_text(encoding="utf-8")
        assert text in file_contents, (
            f"Expected to find {text!r} in {task_fs_path}, but it was not present, found: {file_contents}."
        )
        return self

    def assert_file_contains_text(self, file : Path, text):
        file_contents = file.read_text(encoding="utf-8")
        assert text in file_contents, (
            f"Expected to find {text!r} in {file}, but it was not present, found: {file_contents}."
        )
        return self

    def assert_document_exists(self, document):
        document_path = Path(self.app_query.get_vault_root()) / document
        assert document_path.exists()
        return self

    def assert_not_document_exists(self, document):
        document_path = Path(self.app_query.get_vault_root()) / document
        assert not document_path.exists()
        return self

    def with_domain_1_hours_5_tasks(self):
        self.use_cases.add_domain(None, "domain_1_hours")
        self.ctx.domain_1_hours_id = self.app_query.domain_repo.get_scalar_where("id", "name", "domain_1_hours")
        self.use_cases.set_selected_domain(self.ctx.domain_1_hours_id)

        self.use_cases.add_task("task 1: years", None, self.ctx.domain_1_hours_id)
        self.ctx.task_1_years_id = self.app_query.get_task_id_from_task_name("task 1: years")

        self.use_cases.add_task("task 2: quarters", None, self.ctx.domain_1_hours_id)
        self.ctx.task_2_quarters_id = self.app_query.get_task_id_from_task_name("task 2: quarters")

        self.use_cases.add_task("task 3: months", None, self.ctx.domain_1_hours_id)
        self.ctx.task_3_months_id = self.app_query.get_task_id_from_task_name("task 3: months")

        self.use_cases.add_task("task 4: weeks", None, self.ctx.domain_1_hours_id)
        self.ctx.task_4_weeks_id = self.app_query.get_task_id_from_task_name("task 4: weeks")

        self.use_cases.add_task("task 5: days", None, self.ctx.domain_1_hours_id)
        self.ctx.task_5_days_id = self.app_query.get_task_id_from_task_name("task 5: days")

        return self

    def iterate_one_year_of_periods_unit_hours(self, detail_level: int):

        current = self.ctx.clock.now()
        previous_week = None

        for _ in range(365):

            if detail_level >= 1 and current.month == 1 and current.day == 1:
                (
                    # yearly
                    self.select_task("task 1: years")
                    .fsm_dispatch_start_selected_task()
                    .clock_advance_hours(1)
                    .end_timebox()
                )

            if detail_level >= 2 and current.month in (1, 4, 7, 10) and current.day == 1:
                (
                    # quarterly
                    self.select_task("task 2: quarters")
                    .fsm_dispatch_start_selected_task()
                    .clock_advance_hours(1)
                    .end_timebox()
                )

            if detail_level >= 3 and current.day == 1:
                (
                    # monthly
                    self.select_task("task 3: months")
                    .fsm_dispatch_start_selected_task()
                    .clock_advance_hours(1)
                    .end_timebox()
                )

            if detail_level >= 4:
                current_week = current.isocalendar()[:2]

                if current_week != previous_week:
                    (
                        # weekly
                        self.select_task("task 4: weeks")
                        .fsm_dispatch_start_selected_task()
                        .clock_advance_hours(1)
                        .end_timebox()
                    )

                previous_week = current_week

            if detail_level >= 5:
                (
                    # daily
                    self.select_task("task 5: days")
                    .fsm_dispatch_start_selected_task()
                    .clock_advance_hours(1)
                    .end_timebox()
                )

            self.ctx.clock.advance_logical_days(1)
            current = self.ctx.clock.now()

        return self

    def session_absent(self):
        self.ctx.app_session.handle_presence_lost()
        return self

    def session_present(self):
        self.ctx.app_session.handle_presence_detected()
        return self

    def session_begin(self):
        self.ctx.app_session.handle_app_started()
        return self

    def session_end(self):
        self.ctx.app_session.handle_app_ended()
        return self


    # two days with absences
    def two_days_with_abenses_1(self):

        self.ctx.app_session = SessionMgr(
            self.app_query.session_repo, self.app_query.absence_repo, self.app_query.timezone_mgr
        )
        self.ctx.app_session.time_zone = "Europe/Berlin"
        self.use_cases.add_domain(None, "2dwa_1")
        self.ctx.projection_2dwa = self.app_query.domain_repo.get_scalar_where("id", "name", "2dwa_1")
        self.use_cases.set_selected_domain(self.ctx.projection_2dwa)

        self.use_cases.add_task("some task", None, self.ctx.projection_2dwa)
        self.ctx.task_some_task = self.app_query.get_task_id_from_task_name("some task")

        for _ in range(2):
            # daily
            (
                self.select_task("some task")
                .session_begin()
                .start_selected_timebox().clock_advance_minutes(25)
                .absent().session_absent().clock_advance_minutes(5)
                .present().session_present().clock_advance_minutes(25)
                .absent().session_absent().clock_advance_minutes(5)
                .present().session_present().end_timebox()
                .session_end()
            )
            self.ctx.clock.advance_logical_days(1)

        return self

    def assert_task_timeboxes_count(self, task_id, expected_count: int):
        actual = self.app_query.day_bounded_timebox_repo.get_row_count_where_task_id(task_id)
        expected = expected_count
        assert expected == actual, f"actual == {actual} expected == {expected}"
        return self

    def assert_records_count(self, repo : Repository, expected_count: int):
        actual = repo.get_row_count()
        expected = expected_count
        assert expected == actual, f"actual == {actual} expected == {expected}"
        return self

    def assert_periods_records_count(self, expected_count: int):
        self.assert_records_count(self.app_query.period_repo, expected_count)
        return self
    def assert_metrics_records_count(self, expected_count: int):
        self.assert_records_count(self.app_query.period_repo, expected_count)
        return self

    def assert_records_count_where_id(self, repo : Repository, task_id : int, expected_count: int):
        actual = self.app_query.metrics_repo.get_row_count_where_task_id(task_id)
        expected = expected_count
        assert expected == actual, f"actual == {actual} expected == {expected}"
        return self
    def assert_records_count_where_id_and_period_type(self, repo : Repository, task_id : int, period_type : str, expected_count: int):
        actual = self.app_query.metrics_repo.get_row_count_where_task_id_and_period_type(task_id, period_type)
        expected = expected_count
        assert expected == actual, f"actual == {actual} expected == {expected}"
        return self
    def assert_metrics_records_count_where_id(self, task_id, expected_count: int):
        self.assert_records_count_where_id(self.app_query.period_repo, task_id, expected_count)
        return self
    def assert_metrics_records_count_where_id_and_period_type(self, task_id, period_type, expected_count: int):
        self.assert_records_count_where_id_and_period_type(self.app_query.period_repo, task_id, period_type, expected_count)
        return self

    # =============================================================
    # DOMAINS
    # =============================================================

    def set_domain_Y_on_task_hierarchy_C(self):
        self.set_domain_on_task_hierarchy(
            task_id=self.ctx.domain_X_task_C_id,  # task_name="C"
            domain_id=self.ctx.domain_Y_id  # domain_name="Y"
        )
        return self



    def add_domain_Y(self):
        self.add_domain(parent_domain_id=None, domain_name="Y")
        self.ctx.domain_Y_id = self.app_query.domain_repo.get_scalar_where("id", "name", "Y")
        return self

    # Domain ke1
    # └── a
    #     ├── a1
    #     └── a2
    def create_knowledgebase_folder_A_A1_A2(self):
        self.add_knowledgebase_folder(
            name="a",
            parent_id=None,
        )
        self.ctx.a_id = self.app_query.get_knowledgebase_folder_id_from_name("a")
        self.add_knowledgebase_folder(
            name="a1",
            parent_id=self.ctx.a_id,
        )
        self.ctx.a1_id = self.app_query.get_knowledgebase_folder_id_from_name("a1")
        self.add_knowledgebase_folder(
            name="a2",
            parent_id=self.ctx.a_id,
        )
        self.ctx.a2_id = self.app_query.get_knowledgebase_folder_id_from_name("a2")
        self.test__create_knowledgebase_folder_reference_document(
            knowledgebase_folder_id=self.ctx.a1_id
        )
        self.test__create_knowledgebase_folder_reference_document(
            knowledgebase_folder_id=self.ctx.a2_id
        )
        return self

    def create_knowledgebase_folder_domain_KE1_A_A1_A2__with_document_under_A(self):
        self.create_knowledgebase_folder_A_A1_A2()
        self.test__create_knowledgebase_folder_reference_document(
            knowledgebase_folder_id=self.ctx.a_id
        )
        return self

    # Domain X
    # ├── A
    # │   └── A1
    # ├── B
    # │   └── B1
    # └── C
    #     └── C1
    #         └── C1a
    def add_domain_X(self):
        self.add_domain(parent_domain_id=None, domain_name="X")
        self.ctx.domain_X_id = self.app_query.domain_repo.get_scalar_where("id", "name", "X")
        #####
        # A
        #####
        self.add_task(
            task_name="A",
            parent_id=None,
            domain_id=self.ctx.domain_X_id
        )
        self.ctx.domain_X_task_A_id = self.app_query.get_task_id_from_task_name("A")

        self.add_task(
            task_name="A1",
            parent_id=self.ctx.domain_X_task_A_id,
            domain_id=self.ctx.domain_X_id
        )
        self.ctx.domain_X_task_A1_id = self.app_query.get_task_id_from_task_name("A1")

        self.add_task(
            task_name="A2",
            parent_id=self.ctx.domain_X_task_A_id,
            domain_id=self.ctx.domain_X_id
        )
        self.ctx.domain_X_task_A2_id = self.app_query.get_task_id_from_task_name("A2")

        #####
        # B
        #####
        self.add_task(
            task_name="B",
            parent_id=None,
            domain_id=self.ctx.domain_X_id
        )
        self.ctx.domain_X_task_B_id = self.app_query.get_task_id_from_task_name("B")

        self.add_task(
            task_name="B1",
            parent_id=self.ctx.domain_X_task_B_id,
            domain_id=self.ctx.domain_X_id
        )
        self.ctx.domain_X_task_B1_id = self.app_query.get_task_id_from_task_name("B1")

        #####
        # C
        #####
        self.add_task(
            task_name="C",
            parent_id=None,
            domain_id=self.ctx.domain_X_id
        )
        self.ctx.domain_X_task_C_id = self.app_query.get_task_id_from_task_name("C")

        self.add_task(
            task_name="C1",
            parent_id=self.ctx.domain_X_task_C_id,
            domain_id=self.ctx.domain_X_id
        )
        self.ctx.domain_X_task_C1_id = self.app_query.get_task_id_from_task_name("C1")

        self.add_task(
            task_name="C1a",
            parent_id=self.ctx.domain_X_task_C1_id,
            domain_id=self.ctx.domain_X_id
        )
        self.ctx.domain_X_task_C1a_id = self.app_query.get_task_id_from_task_name("C1a")

        self.add_task(
            task_name="C1b",
            parent_id=self.ctx.domain_X_task_C1_id,
            domain_id=self.ctx.domain_X_id
        )
        self.ctx.domain_X_task_C1b_id = self.app_query.get_task_id_from_task_name("C1b")
        return self

    # Domain X
    # └── A
    #     ├── A1
    #     └── A2
    def add_domain_X_simple(self):
        self.add_domain(parent_domain_id=None, domain_name="X")
        self.ctx.domain_X_id = self.app_query.domain_repo.get_scalar_where("id", "name", "X")
        #####
        # A
        #####
        self.add_task(
            task_name="A",
            parent_id=None,
            domain_id=self.ctx.domain_X_id
        )
        self.ctx.domain_X_task_A_id = self.app_query.get_task_id_from_task_name("A")

        self.add_task(
            task_name="A1",
            parent_id=self.ctx.domain_X_task_A_id,
            domain_id=self.ctx.domain_X_id
        )
        self.ctx.domain_X_task_A1_id = self.app_query.get_task_id_from_task_name("A1")

        self.add_task(
            task_name="A2",
            parent_id=self.ctx.domain_X_task_A_id,
            domain_id=self.ctx.domain_X_id
        )
        self.ctx.domain_X_task_A2_id = self.app_query.get_task_id_from_task_name("A2")

        return self

    # C1
    # ├── C1a
    # └── C1b
    def add_knowledgebase_folder_simple(self):
        #####
        # C
        #####
        self.add_knowledgebase_folder(
            name="C1",
            parent_id=None,
        )
        self.ctx.C1 = self.app_query.get_knowledgebase_folder_id_from_name("C1")

        self.add_knowledgebase_folder(
            name="C1a",
            parent_id=self.ctx.C1,
        )
        self.ctx.C1a = self.app_query.get_knowledgebase_folder_id_from_name("C1a")

        self.add_knowledgebase_folder(
            name="C1b",
            parent_id=self.ctx.C1,
        )
        self.ctx.C1b = self.app_query.get_knowledgebase_folder_id_from_name("C1b")

        return self

    def create_C1_task_documents(self):
        self.create_task_documents(
            domain_id=self.ctx.domain_X_id,
            task_id=self.ctx.domain_X_task_C1a_id
        )
        self.create_task_documents(
            domain_id=self.ctx.domain_X_id,
            task_id=self.ctx.domain_X_task_C1b_id
        )
        return self

    def add_C_test_wikilinks(self):
        # Domain X
        # ├── A
        # │   └── A1
        # ├── B
        # │   └── B1
        # └── C
        #     └── C1
        #         ├── C1a
        #         └── C1b
        append_path = self.app_query.vault_path_service.task_fspath(
            self.ctx.domain_X_id,
            self.ctx.domain_X_task_C1a_id
        )

        ref_path = self.app_query.vault_path_service.task_vaultpath(
            self.ctx.domain_X_id,
            self.ctx.domain_X_task_C1b_id
        )

        reference_file = ref_path / "Workbook.md"

        self.append_to_file(
            append_path / "Workbook.md",
            f"\nSee [[{reference_file}]] for the next task.\n"
        )

        return self



    ###############################################################
    def add_deeply_nested_domain(self):
        self.add_domain(
            parent_domain_id=None,
            domain_name="deeply_nested_domain"
        )
        self.ctx.deeply_nested_domain = self.app_query.domain_repo.get_scalar_where("id", "name", "deeply_nested_domain")
        #####
        # A
        #####
        self.add_domain(
            parent_domain_id=self.ctx.deeply_nested_domain,
            domain_name="A"
        )
        self.ctx.a = self.app_query.get_domain_id_from_name("A")

        #####
        # B
        #####
        self.add_domain(
            parent_domain_id=self.ctx.a,
            domain_name="B"
        )
        self.ctx.b = self.app_query.get_domain_id_from_name("B")

        #####
        # C
        #####
        self.add_domain(
            parent_domain_id=self.ctx.b,
            domain_name="C"
        )
        self.ctx.c = self.app_query.get_domain_id_from_name("C")

        ###########
        # C1 tasks
        ###########
        self.add_task(
            task_name="C1",
            parent_id=None,
            domain_id=self.ctx.c
        )
        self.ctx.c1 = self.app_query.get_task_id_from_task_name("C1")

        self.add_task(
            task_name="C1a",
            parent_id=self.ctx.c1,
            domain_id=self.ctx.c
        )
        self.ctx.c1a = self.app_query.get_task_id_from_task_name("C1a")

        self.add_task(
            task_name="C1b",
            parent_id=self.ctx.c1,
            domain_id=self.ctx.c
        )
        self.ctx.c1b = self.app_query.get_task_id_from_task_name("C1b")

        ###########
        # D1 tasks
        ###########
        self.add_task(
            task_name="D1",
            parent_id=None,
            domain_id=self.ctx.c
        )
        self.ctx.d1 = self.app_query.get_task_id_from_task_name("D1")

        self.add_task(
            task_name="D1a",
            parent_id=self.ctx.d1,
            domain_id=self.ctx.c
        )
        self.ctx.d1a = self.app_query.get_task_id_from_task_name("D1a")

        self.add_task(
            task_name="D1b",
            parent_id=self.ctx.d1,
            domain_id=self.ctx.c
        )
        self.ctx.d1b = self.app_query.get_task_id_from_task_name("D1b")

        ###########
        # E1 tasks
        ###########
        self.add_task(
            task_name="E1",
            parent_id=None,
            domain_id=self.ctx.c
        )
        self.ctx.e1 = self.app_query.get_task_id_from_task_name("E1")

        self.add_task(
            task_name="E1a",
            parent_id=self.ctx.e1,
            domain_id=self.ctx.c
        )
        self.ctx.e1a = self.app_query.get_task_id_from_task_name("E1a")

        self.add_task(
            task_name="E1b",
            parent_id=self.ctx.e1,
            domain_id=self.ctx.c
        )
        self.ctx.e1b = self.app_query.get_task_id_from_task_name("E1b")
        return self

    def create_deeply_nested_domain_task_documents(self):
        self.create_task_documents(
            domain_id=self.ctx.c,
            task_id=self.ctx.c1a
        )
        self.create_task_documents(
            domain_id=self.ctx.c,
            task_id=self.ctx.c1b
        )
        return self

    def add_deeply_nested_domain_wikilinks(self):
        # Domain X
        # ├── A
        # │   └── A1
        # ├── B
        # │   └── B1
        # └── C
        #     └── C1
        #         ├── C1a
        #         └── C1b
        append_path = self.app_query.vault_path_service.task_fspath(
            self.ctx.c,
            self.ctx.c1a
        )

        ref_path = self.app_query.vault_path_service.task_vaultpath(
            self.ctx.c,
            self.ctx.c1b
        )

        reference_file = ref_path / "Workbook.md"

        self.append_to_file(
            append_path / "Workbook.md",
            f"\nSee [[{reference_file}]] for the next task.\n"
        )

        return self

        ###############################################################


    def add_deeply_nested_wide_domain(self):
        self.add_domain(parent_domain_id=None, domain_name="deeply_nested_wide_domain")
        self.ctx.deeply_nested_domain = self.app_query.domain_repo.get_scalar_where("id", "name",
                                                                                    "deeply_nested_wide_domain")
        #####
        # A
        #####
        self.add_task(
            task_name="A",
            parent_id=None,
            domain_id=self.ctx.deeply_nested_domain
        )
        self.ctx.a = self.app_query.get_task_id_from_task_name("A")

        #####
        # B
        #####
        self.add_task(
            task_name="B",
            parent_id=self.ctx.a,
            domain_id=self.ctx.deeply_nested_domain
        )
        self.ctx.b = self.app_query.get_task_id_from_task_name("B")

        #####
        # C
        #####
        self.add_task(
            task_name="C",
            parent_id=self.ctx.b,
            domain_id=self.ctx.deeply_nested_domain
        )
        self.ctx.c = self.app_query.get_task_id_from_task_name("C")

        self.add_task(
            task_name="C1",
            parent_id=self.ctx.c,
            domain_id=self.ctx.deeply_nested_domain
        )
        self.ctx.c1 = self.app_query.get_task_id_from_task_name("C1")

        self.add_task(
            task_name="C1a",
            parent_id=self.ctx.c1,
            domain_id=self.ctx.deeply_nested_domain
        )
        self.ctx.c1a = self.app_query.get_task_id_from_task_name("C1a")

        self.add_task(
            task_name="C1b",
            parent_id=self.ctx.c1,
            domain_id=self.ctx.deeply_nested_domain
        )
        self.ctx.c1b = self.app_query.get_task_id_from_task_name("C1b")
        return self

    def create_deeply_nested_wide_domain_task_documents(self):
        self.create_task_documents(
            domain_id=self.ctx.deeply_nested_domain,
            task_id=self.ctx.c1a
        )
        self.create_task_documents(
            domain_id=self.ctx.deeply_nested_domain,
            task_id=self.ctx.c1b
        )
        return self

    def add_deeply_nested_wide_domain_wikilinks(self):
        # Domain X
        # ├── A
        # │   └── A1
        # ├── B
        # │   └── B1
        # └── C
        #     └── C1
        #         ├── C1a
        #         └── C1b
        append_path = self.app_query.vault_path_service.task_fspath(
            self.ctx.deeply_nested_domain,
            self.ctx.c1a
        )

        ref_path = self.app_query.vault_path_service.task_vaultpath(
            self.ctx.deeply_nested_domain,
            self.ctx.c1b
        )

        reference_file = ref_path / "Workbook.md"

        self.append_to_file(
            append_path / "Workbook.md",
            f"\nSee [[{reference_file}]] for the next task.\n"
        )

        return self
        ###############################################################

    def create_X_knowledgebase_folder_documents(self):

        self.test__create_knowledgebase_folder_reference_document(
            knowledgebase_folder_id = self.ctx.domain_X_task_A1_id
        )

        self.test__create_knowledgebase_folder_reference_document(
            knowledgebase_folder_id = self.ctx.domain_X_task_A2_id
        )

        return self


    def create_C1ab_documents(self):

        self.test__create_knowledgebase_folder_reference_document(
            knowledgebase_folder_id = self.ctx.C1a
        )

        self.test__create_knowledgebase_folder_reference_document(
            knowledgebase_folder_id = self.ctx.C1b
        )

        return self

    def create_X_task_documents(self):

        self.create_task_documents(
            domain_id = self.ctx.domain_X_id,
            task_id = self.ctx.domain_X_task_A1_id
        )

        self.create_task_documents(
            domain_id = self.ctx.domain_X_id,
            task_id = self.ctx.domain_X_task_A2_id
        )

        return self

    def add_C1ab_test_wikilinks(self):
        self.add_knowledgebase_folder_wiki_link(
            document_knowledgebase_folder_id=self.ctx.C1a,
            document_filename="Reference.md",
            referenced_knowledgebase_folder_id=self.ctx.C1b,
            reference_filename="Reference.md",
            text_before_reference="\nSee ",
            text_after_reference=".\n"
        )
        self.add_knowledgebase_folder_wiki_link(
            document_knowledgebase_folder_id=self.ctx.C1b,
            document_filename="Reference.md",
            referenced_knowledgebase_folder_id=self.ctx.C1a,
            reference_filename="Reference.md",
            text_before_reference="\nSee ",
            text_after_reference=".\n"
        )
        return self

    def add_X_test_wikilinks(self):
        self.add_task_wiki_link(
            document_domain_id=self.ctx.domain_X_id,
            document_task_id=self.ctx.domain_X_task_A1_id,
            document_filename="Workbook.md",
            referenced_domain_id=self.ctx.domain_X_id,
            referenced_task_id=self.ctx.domain_X_task_A2_id,
            reference_filename="Workbook.md",
            text_before_reference="\nSee ",
            text_after_reference=".\n"
        )
        return self

    def add_domain_A(self):
        self.add_domain(parent_domain_id=None, domain_name="A")
        self.ctx.domain_A_id = self.app_query.domain_repo.get_scalar_where("id", "name", "A")
        return self

    def add_domain_A1(self):
        self.add_domain(parent_domain_id=self.ctx.domain_A_id, domain_name="A1")
        self.ctx.domain_A1_id = self.app_query.domain_repo.get_scalar_where("id", "name", "A1")
        return self

    def select_domain_A1(self):
        self.select_domain_id(self.ctx.domain_A1_id)
        return self

    def select_domain(self, domain_name: str): return self.select_domain_from_name(domain_name)

    def select_domain_from_name(self, domain_name: str):
        domain_id = self.app_query.get_domain_id_from_name(domain_name)
        self.select_domain_id(domain_id)
        return self

    def add_domain_A1a(self):
        self.add_domain(parent_domain_id=self.ctx.domain_A1_id, domain_name="A1a")
        self.ctx.domain_A1a_id = self.app_query.domain_repo.get_scalar_where("id", "name", "A1a")
        return self

    def add_domain_A1b(self):
        self.add_domain(parent_domain_id=self.ctx.domain_A1_id, domain_name="A1b")
        self.ctx.domain_A1b_id = self.app_query.domain_repo.get_scalar_where("id", "name", "A1b")
        return self

    def add_domain_A2(self):
        self.add_domain(parent_domain_id=self.ctx.domain_A_id, domain_name="A2")
        self.ctx.domain_A2_id = self.app_query.domain_repo.get_scalar_where("id", "name", "A2")
        return self

    def add_domain_B(self):
        self.add_domain(parent_domain_id=None, domain_name="B")
        self.ctx.domain_B_id = self.app_query.domain_repo.get_scalar_where("id", "name", "B")
        return self

    def add_domain_B1(self):
        self.add_domain(parent_domain_id=self.ctx.domain_B_id, domain_name="B1")
        self.ctx.domain_B1_id = self.app_query.domain_repo.get_scalar_where("id", "name", "B1")
        return self

    def add_domain_B1a(self):
        self.add_domain(parent_domain_id=self.ctx.domain_B1_id, domain_name="B1a")
        self.ctx.domain_B1a_id = self.app_query.domain_repo.get_scalar_where("id", "name", "B1a")
        return self

    def add_domain_B2(self):
        self.add_domain(parent_domain_id=self.ctx.domain_B_id, domain_name="B2")
        self.ctx.domain_B2_id = self.app_query.domain_repo.get_scalar_where("id", "name", "B2")
        return self

    # =============================================================
    # TASKS BELONGING TO THE DOMAINS
    # =============================================================
    # add_task: name, parent_id, projection_id
    def add_tasks_to_A1(self):
        self.add_task(
            task_name="A1_t1",
            parent_id=None,
            domain_id=self.ctx.domain_A1_id
        )
        # A1 tasks
        self.ctx.task_A1_t1_id = self.app_query.get_task_id_from_task_name("A1_t1")

        self.add_task(
            task_name="A1_t2",
            parent_id=None,
            domain_id=self.ctx.domain_A1_id
        )
        self.ctx.task_A1_t2_id = self.app_query.get_task_id_from_task_name("A1_t2")
        return self

    def create_A1_task_documents(self):
        self.create_task_documents(self.ctx.domain_A1_id, self.ctx.task_A1_t1_id)
        self.create_task_documents(self.ctx.domain_A1_id, self.ctx.task_A1_t2_id)
        return self


    def path_contains_string(self, path, string):
        pos = str(path).find(string)
        contains = (pos != -1)
        return contains

    def assert_A1_active_task_document_naming(self):
        document_dir = self.app_query.vault_path_service.task_fspath(self.ctx.domain_A1_id, self.ctx.task_A1_t1_id)
        task_name = self.app_query.get_task_name(self.ctx.task_A1_t1_id)
        assert str(document_dir).endswith(task_name)
        assert self.path_contains_string(document_dir, "Active")
        assert not self.path_contains_string(document_dir, "Completed")
        assert document_dir.exists()

    def A1_document_dir_exists(self):
        document_dir = self.app_query.vault_path_service.task_fspath(self.ctx.domain_A1_id,
                                                                        self.ctx.task_A1_t1_id)
        return Path(document_dir).exists()

    def assert_A1_completed_task_document_naming(self):
        document_dir = self.app_query.vault_path_service.task_fspath(self.ctx.domain_A1_id, self.ctx.task_A1_t1_id)
        assert str(document_dir).endswith(
            f"({self.ctx.task_A1_t1_id})"
        )
        assert self.path_contains_string(document_dir, "Completed")
        assert not self.path_contains_string(document_dir, "Active")
        assert document_dir.exists()

    def add_tasks_to_A1a(self):
        # A1a tasks
        self.add_task(
            task_name="A1a_t1",
            parent_id=None,
            domain_id=self.ctx.domain_A1a_id
        )
        self.ctx.task_A1a_t1_id = self.app_query.get_task_id_from_task_name("A1a_t1")

        self.add_task(
            task_name="A1a_t2",
            parent_id=None,
            domain_id=self.ctx.domain_A1a_id
        )
        self.ctx.task_A1a_t2_id = self.app_query.get_task_id_from_task_name("A1a_t2")
        return self

    def create_A1a_task_documents(self):
        self.create_task_documents(self.ctx.domain_A1a_id, self.ctx.task_A1a_t1_id)
        self.create_task_documents(self.ctx.domain_A1a_id, self.ctx.task_A1a_t2_id)
        return self

    def add_tasks_to_A1b(self):
        # A1b tasks
        self.add_task(
            task_name="A1b_t1",
            parent_id=None,
            domain_id=self.ctx.domain_A1b_id
        )
        self.ctx.task_A1b_t1_id = self.app_query.get_task_id_from_task_name("A1b_t1")

        self.add_task(
            task_name="A1b_t2",
            parent_id=None,
            domain_id=self.ctx.domain_A1b_id
        )
        self.ctx.task_A1b_t2_id = self.app_query.get_task_id_from_task_name("A1b_t2")
        return self

    def create_A1b_task_documents(self):
        self.create_task_documents(self.ctx.domain_A1b_id, self.ctx.task_A1b_t1_id)
        self.create_task_documents(self.ctx.domain_A1b_id, self.ctx.task_A1b_t2_id)
        return self

    def add_tasks_to_A2(self):
        # A2 task
        self.add_task(
            task_name="A2_t1",
            parent_id=None,
            domain_id=self.ctx.domain_A2_id
        )
        self.ctx.task_A2_t1_id = self.app_query.get_task_id_from_task_name("A2_t1")
        return self

    def create_A2_task_documents(self):
        self.create_task_documents(self.ctx.domain_A2_id, self.ctx.task_A2_t1_id)
        return self

    def add_tasks_to_B1(self):
        # B1 task
        self.add_task(
            task_name="B1_t1",
            parent_id=None,
            domain_id=self.ctx.domain_B1_id
        )
        self.ctx.task_B1_t1_id = self.app_query.get_task_id_from_task_name("B1_t1")
        return self

    def create_B1_task_documents(self):
        self.create_task_documents(self.ctx.domain_B1_id, self.ctx.task_B1_t1_id)
        return self

    def add_tasks_to_B1a(self):
        # B1a task
        self.add_task(
            task_name="B1a_t1",
            parent_id=None,
            domain_id=self.ctx.domain_B1a_id
        )
        self.ctx.task_B1a_t1_id = self.app_query.get_task_id_from_task_name("B1a_t1")
        return self

    def create_B1a_task_documents(self):
        self.create_task_documents(self.ctx.domain_B1a_id, self.ctx.task_B1a_t1_id)
        return self

    def add_tasks_to_B2(self):
        # B2 task
        self.add_task(
            task_name="B2_t1",
            parent_id=None,
            domain_id=self.ctx.domain_B2_id
        )
        self.ctx.task_B2_t1_id = self.app_query.get_task_id_from_task_name("B2_t1")
        return self

    def create_B2_task_documents(self):
        self.create_task_documents(self.ctx.domain_B2_id, self.ctx.task_B2_t1_id)
        return self



    def add_domain_reset_test_hierarchy(self):
        self.add_domain_A()
        self.add_domain_A1()
        self.add_domain_A1a()
        self.add_domain_A1b()
        self.add_domain_A2()

        self.add_domain_B()
        self.add_domain_B1()
        self.add_domain_B1a()
        self.add_domain_B2()

        self.add_tasks_to_A1()
        self.add_tasks_to_A1a()
        self.add_tasks_to_A1b()
        self.add_tasks_to_A2()
        self.add_tasks_to_B1a()
        self.add_tasks_to_B2()
        return self

    def append_text_to_task_document_from_name(
            self,
            domain_name: str,
            task_name: str,
            document: str,
            text: str
    ):
        self.append_text_to_task_document(
            domain_id=self.app_query.get_domain_id_from_name(domain_name),
            task_id=self.app_query.get_task_id_from_task_name(task_name),
            document=document,
            text=text
        )
        return

    def append_text_to_task_document(
            self,
            domain_id : int,
            task_id : int,
            document: str,
            text : str
    ):
        append_path = self.app_query.vault_path_service.task_fspath(
            domain_id,
            task_id
        )
        self.append_to_file(
            append_path / document, text
        )

    def add_test_wikilinks(self):

        ref_path = self.app_query.vault_path_service.task_vaultpath(
            self.ctx.domain_A1_id,
            self.ctx.task_A1_t2_id
        )
        reference_file = ref_path / "Workbook.md"
        text = f"\nSee [[{reference_file}]] for the next task.\n"

        self.append_text_to_task_document(
            domain_id=self.ctx.domain_A1_id,
            task_id=self.ctx.task_A1_t1_id,
            document="Workbook.md",
            text=text
        )
        return self

    def assert_domain_name_id(self, domain_name : str, domain_id : int):
        domain_id_from_name = self.app_query.get_domain_id(domain_name)
        assert domain_id_from_name == domain_id
        return self

    def select_domain_id(self, domain_id : int):
        self.use_cases.set_selected_domain(domain_id)
        return self

    def add_test_domain(self):
        self.add_domain(parent_domain_id=None, domain_name="test_domain")
        self.assert_domain_name_id(domain_name="test_domain", domain_id=1)
        self.select_domain_id(1)
        return self

    def delete_task_from_name(self, domain_name, task_name):
        task_id = self.app_query.get_task_id_from_task_name(task_name)
        domain_id = self.app_query.get_domain_id_from_name(domain_name)
        self.use_cases.delete_task(domain_id, task_id)
        return self

    def move_task_up_from_name(self, task_name):
        task_id = self.app_query.get_task_id_from_task_name(task_name)
        self.use_cases.move_task_up(task_id)
        return self

    def move_knowledgebase_folder_up_from_name(self, knowledgebase_folder_name):
        knowledgebase_folder_id = self.app_query.get_knowledgebase_folder_id_from_name(knowledgebase_folder_name)
        self.use_cases.move_knowledgebase_folder_up(knowledgebase_folder_id)
        return self

    def promote_task_from_name(self, domain_name, task_name):
        task_id = self.app_query.get_task_id_from_task_name(task_name)
        domain_id = self.app_query.get_domain_id_from_name(domain_name)
        self.use_cases.promote_task(domain_id, task_id)
        return self
    def dissolve_domain_from_name(self, domain_name):
        domain_id = self.app_query.get_domain_id_from_name(domain_name)
        self.use_cases.dissolve_domain(domain_id)
        return self

    def add_statistical_domain(
            self,
            domain_name="statistical_domain",
            root_task_count=26,
            subtasks_per_root=10,
    ):
        self.add_domain(
            parent_domain_id=None,
            domain_name=domain_name,
        )

        domain_id = self.app_query.domain_repo.get_scalar_where(
            "id",
            "name",
            domain_name,
        )

        for i in range(root_task_count):
            root_name = chr(ord("A") + i)

            self.add_task(
                task_name=root_name,
                parent_id=None,
                domain_id=domain_id,
            )

            root_id = self.app_query.get_task_id_from_task_name(root_name)

            for j in range(1, subtasks_per_root + 1):
                self.add_task(
                    task_name=f"{root_name}{j}",
                    parent_id=root_id,
                    domain_id=domain_id,
                )

        return self

    def dataset_ABC123(self):
        self.ctx.app_session = SessionMgr(
            self.app_query.session_repo, self.app_query.absence_repo, self.app_query.timezone_mgr
        )
        self.ctx.app_session.time_zone = "Europe/Berlin"
        create_dataset_ABC123(self.use_cases, self.app_query)
        self.ctx.ABC123.domain_A = self.app_query.domain_repo.get_scalar_where("id", "name", "A")
        self.ctx.ABC123.A1 = self.app_query.get_task_id_from_task_name("A1")
        self.ctx.ABC123.A2 = self.app_query.get_task_id_from_task_name("A2")
        self.ctx.ABC123.A3 = self.app_query.get_task_id_from_task_name("A3")
        self.ctx.ABC123.domain_B = self.app_query.domain_repo.get_scalar_where("id", "name", "B")
        self.ctx.ABC123.B1 = self.app_query.get_task_id_from_task_name("B1")
        self.ctx.ABC123.B2 = self.app_query.get_task_id_from_task_name("B2")
        self.ctx.ABC123.B3 = self.app_query.get_task_id_from_task_name("B3")
        self.ctx.ABC123.domain_C = self.app_query.domain_repo.get_scalar_where("id", "name", "C")
        self.ctx.ABC123.C1 = self.app_query.get_task_id_from_task_name("C1")
        self.ctx.ABC123.C2 = self.app_query.get_task_id_from_task_name("C2")
        self.ctx.ABC123.C3 = self.app_query.get_task_id_from_task_name("C3")

        # self.simple_add_task_wikilink(
        #     document_domain_id=self.ctx.ABC123.domain_A,
        #     document_task_id=self.ctx.ABC123.A1,
        #     referenced_domain_id=self.ctx.ABC123.domain_A,
        #     referenced_task_id=self.ctx.ABC123.A2,
        # )
        #
        # self.simple_add_task_wikilink(
        #     document_domain_id=self.ctx.ABC123.domain_A,
        #     document_task_id=self.ctx.ABC123.A2,
        #     referenced_domain_id=self.ctx.ABC123.domain_A,
        #     referenced_task_id=self.ctx.ABC123.A3,
        # )
        #
        # self.simple_add_task_wikilink(
        #     document_domain_id=self.ctx.ABC123.domain_A,
        #     document_task_id=self.ctx.ABC123.A3,
        #     referenced_domain_id=self.ctx.ABC123.domain_B,
        #     referenced_task_id=self.ctx.ABC123.B1,
        # )
        #
        # self.simple_add_task_wikilink(
        #     document_domain_id=self.ctx.ABC123.domain_B,
        #     document_task_id=self.ctx.ABC123.B1,
        #     referenced_domain_id=self.ctx.ABC123.domain_B,
        #     referenced_task_id=self.ctx.ABC123.B2,
        # )
        #
        # self.simple_add_task_wikilink(
        #     document_domain_id=self.ctx.ABC123.domain_B,
        #     document_task_id=self.ctx.ABC123.B2,
        #     referenced_domain_id=self.ctx.ABC123.domain_B,
        #     referenced_task_id=self.ctx.ABC123.B3,
        # )
        #
        # self.simple_add_task_wikilink(
        #     document_domain_id=self.ctx.ABC123.domain_B,
        #     document_task_id=self.ctx.ABC123.B3,
        #     referenced_domain_id=self.ctx.ABC123.domain_C,
        #     referenced_task_id=self.ctx.ABC123.C1,
        # )
        #
        # self.simple_add_task_wikilink(
        #     document_domain_id=self.ctx.ABC123.domain_C,
        #     document_task_id=self.ctx.ABC123.C1,
        #     referenced_domain_id=self.ctx.ABC123.domain_C,
        #     referenced_task_id=self.ctx.ABC123.C2,
        # )
        #
        # self.simple_add_task_wikilink(
        #     document_domain_id=self.ctx.ABC123.domain_C,
        #     document_task_id=self.ctx.ABC123.C2,
        #     referenced_domain_id=self.ctx.ABC123.domain_C,
        #     referenced_task_id=self.ctx.ABC123.C3,
        # )
        #
        # self.simple_add_task_wikilink(
        #     document_domain_id=self.ctx.ABC123.domain_C,
        #     document_task_id=self.ctx.ABC123.C3,
        #     referenced_domain_id=self.ctx.ABC123.domain_A,
        #     referenced_task_id=self.ctx.ABC123.A1,
        # )

        return self

    def dataset_KB_ABC123(self):
        self.ctx.app_session = SessionMgr(
            self.app_query.session_repo, self.app_query.absence_repo, self.app_query.timezone_mgr
        )
        self.ctx.app_session.time_zone = "Europe/Berlin"
        create_dataset_KB_ABC123(self.use_cases, self.app_query)
        self.ctx.ABC123.domain_A = self.app_query.domain_repo.get_scalar_where("id", "name", "A")
        self.ctx.ABC123.A1 = self.app_query.get_task_id_from_task_name("A1")
        self.ctx.ABC123.A2 = self.app_query.get_task_id_from_task_name("A2")
        self.ctx.ABC123.A3 = self.app_query.get_task_id_from_task_name("A3")
        self.ctx.ABC123.domain_B = self.app_query.domain_repo.get_scalar_where("id", "name", "B")
        self.ctx.ABC123.B1 = self.app_query.get_task_id_from_task_name("B1")
        self.ctx.ABC123.B2 = self.app_query.get_task_id_from_task_name("B2")
        self.ctx.ABC123.B3 = self.app_query.get_task_id_from_task_name("B3")
        self.ctx.ABC123.domain_C = self.app_query.domain_repo.get_scalar_where("id", "name", "C")
        self.ctx.ABC123.C1 = self.app_query.get_task_id_from_task_name("C1")
        self.ctx.ABC123.C2 = self.app_query.get_task_id_from_task_name("C2")
        self.ctx.ABC123.C3 = self.app_query.get_task_id_from_task_name("C3")

        return self

    def assert_wikilink_exists(
            self,
            document_domain_id : int,
            document_task_id : int,
            referenced_domain_id : int,
            referenced_task_id : int,
    ):
        document_dir_vaultpath = self.app_query.vault_path_service.task_vaultpath(
            document_domain_id, document_task_id
        )
        document_dir_fs_path = self.app_query.vault_path_service.task_fspath(
            document_domain_id, document_task_id
        )
        referenced_dir_vaultpath = self.app_query.vault_path_service.task_vaultpath(
            referenced_domain_id, referenced_task_id
        )

        # Vault should contain Active/A/root_a/A1
        self.assert_document_exists(
            document_dir_vaultpath / "Workbook.md"
        )

        self.assert_file_contains_text(
            file=document_dir_fs_path / "Workbook.md",
            text=f"{referenced_dir_vaultpath}/Workbook.md"
        )