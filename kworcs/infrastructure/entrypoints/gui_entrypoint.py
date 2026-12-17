import logging
import sys
import tkinter as tk

from kworcs.application.ApplicationServices.SessionMgr import SessionMgr
from kworcs.application.ApplicationServices.EnvironmentPaths import EnvironmentPaths
from kworcs.application.ApplicationServices.ThemeMgr import ThemeMgr
from kworcs.application.Events.AppStarted import AppStarted
from kworcs.application.Events.event_registry.EventRegistry import EventRegistry
from kworcs.domain.event_publishers.ThemeChangedPublisher import ThemeChangedPublisher
from kworcs.domain.use_case_facades.UseCases import UseCases
from kworcs.domain.use_cases.data.InitialiseApplicationData import InitialiseApplicationData
from kworcs.infrastructure.database.repositories.AppStateRepo import AppStateRepo
from kworcs.infrastructure.events.EventBus import EventBus
from kworcs.domain.use_case_facades.PostFsmUseCases import PostFsmUseCases
from kworcs.infrastructure.bootstrap.AppFactory import AppFactory
from kworcs.infrastructure.events.TemporalEventHandler import TemporalEventHandler
from kworcs.infrastructure.events.TemporalEventScheduler import TemporalEventScheduler
from kworcs.infrastructure.events.dispatcher.InvocationDispatcher import InvocationDispatcher
from kworcs.infrastructure.events.dispatcher.UiThreadDispatcher import UiThreadDispatcher
from kworcs.ui.GuiRoot import GuiRoot


def main(argv=None):
    env = AppFactory.resolve_environment(argv)
    environment_paths = EnvironmentPaths(env)
    app_config = AppFactory.get_app_config(env, environment_paths)
    log_config = AppFactory.get_log_config(
        env,
        environment_paths
    )

    logger = logging.getLogger(__name__)
    logger.info("Created logger in gui_entrypoint::main")

    container = AppFactory.initialise_di_container(app_config, log_config, env, environment_paths)
    logger.info("initialised di container")

    gui_root = container.resolve(GuiRoot)
    logger.info("resolved root")

    container.register(
        InvocationDispatcher,
        instance=UiThreadDispatcher(gui_root)
    )
    event_bus = container.resolve(EventBus)

    temporal_event_handler = container.resolve(TemporalEventHandler)
    app_session = container.resolve(SessionMgr)
    ui_dispatcher = container.resolve(InvocationDispatcher)
    EventRegistry.register_heart_beat_event_handler(
        event_bus,
        temporal_event_handler,
        app_session,
        ui_dispatcher
    )
    logger.info("registered heartbeat event handler")
    post_fsm_use_cases = container.resolve(PostFsmUseCases)

    app_state = container.resolve(AppStateRepo)
    app_state.set_kvp_int("obsidian_service_active", 1)



    fsm_dispatcher = gui_root.fsm_dispatcher
    absence_detection_service = gui_root.absence_detection_service

    EventRegistry.register_fsm_events(event_bus, post_fsm_use_cases)
    EventRegistry.register_gui_events(event_bus, gui_root)
    #EventRegistry.register_app_session(event_bus, app_session)


    EventRegistry.register_absence_detection_event(
        fsm_dispatcher,
        event_bus,
        ui_dispatcher,
        app_session,
        absence_detection_service
    )
    logger.info("registered absence detection service")
    gui_root.use_cases.initialise_domain_data()
    logger.info("initialised domain data")

    # container.resolve(AppStateRepo)
    # container.resolve(ThemeMgr)
    # container.resolve(ThemeChangedPublisher)
    # container.resolve(InitialiseApplicationData)

    gui_root.use_cases.initialise_application_data()
    logger.info("initialised application data")

    gui_root.update_idletasks()
    gui_root.deiconify()

    container.resolve(TemporalEventScheduler).start()
    logger.info("started temporal event scheduler")
    use_cases = container.resolve(UseCases)
    use_cases.repair_all_temporal_records()

    event_bus.publish(AppStarted())
    logger.info("published AppStarted")

    logger.info("starting gui_root mainloop")
    gui_root.mainloop()
    logger.info("returned from gui_root mainloop")



if __name__ == "__main__":
    sys.exit(main())
