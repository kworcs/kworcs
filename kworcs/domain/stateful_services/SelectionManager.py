import logging
from dataclasses import dataclass
from enum import Enum, auto

from kworcs.domain.stateless_services.Obsidian.VaultPathService import VaultPathService
from kworcs.infrastructure.database.repositories.AppStateRepo import AppStateRepo
from kworcs.infrastructure.database.repositories.DomainRepo import DomainRepo
from kworcs.infrastructure.database.repositories.KnowledgebaseFolderRepo import KnowledgebaseFolderRepo
from kworcs.infrastructure.database.repositories.TaskRepo import TaskRepo


class SelectedTab(Enum):
    TASK = auto()
    KNOWLEDGEBASE = auto()
    REPORTS = auto()
    CHARTS = auto()
    ADMIN = auto()

class SelectedChartTab(Enum):
    PIE = auto()
    LINE = auto()
    BAR = auto()

class SelectionType(Enum):
    TASK_ELEMENT = auto()
    KNOWLEDGEBASE_ELEMENT = auto()

@dataclass
class SelectionManager:
    domain_repo: DomainRepo
    task_repo : TaskRepo
    knowledgebase_repo : KnowledgebaseFolderRepo
    app_state_repo: AppStateRepo
    vault_path_service: VaultPathService

    def __post_init__(self):
        self.logger = logging.getLogger(__name__)

    def get_selected_tab(self):
        pass
    def set_selected_tab(self, selection : SelectionType):
        pass

    def get_selected_task(self, domain_id) -> int:
        return self.get_selection(SelectionType.TASK_ELEMENT, domain_id)

    def set_selected_task(self, new_selected_task_id, domain_id, nodepath) -> bool:
        #return self.set_selection(new_selected_task_id, domain_id, SelectionType.TASK_ELEMENT, nodepath)
        selection_type = SelectionType.TASK_ELEMENT
        selected_column = self._get_selection_column(selection_type)
        previous_column = self._get_previous_selection_column(selection_type)

        currently_selected_task_id = self.domain_repo.get_selected_task(domain_id)

        if new_selected_task_id == currently_selected_task_id:
            self.logger.debug(
                "%s already selected for node: %s",
                selection_type,
                nodepath,
            )
            return False

        self.logger.debug(
            "Updating %s selection in database for node: %s",
            selection_type,
            nodepath,
        )

        self.domain_repo.set_int_where_id(
            field_name=selected_column,
            value=new_selected_task_id,
            id_value=domain_id,
        )

        self.domain_repo.set_int_where_id(
            field_name=previous_column,
            value=currently_selected_task_id,
            id_value=domain_id,
        )

        return True

    def revert_to_previous_task_selection(self, domain_id) -> int | None:
        return self.revert_to_previous_selection(domain_id, SelectionType.TASK_ELEMENT)

    def set_selected_knowledgebase_folder(self, knowledgebase_folder_id) -> bool:
        currently_selected_knowledgebase_folder_id = self.app_state_repo.get_selected_knowledgebase_folder_id()
        if knowledgebase_folder_id == currently_selected_knowledgebase_folder_id:
            self.logger.debug(
                "%s already selected for node: %s",
                SelectionType.KNOWLEDGEBASE_ELEMENT,
                self.vault_path_service.knowledgebase_logicalpath(knowledgebase_folder_id)
            )
            return False

        self.logger.debug(
            "Updating %s selection in database for node: %s",
            SelectionType.KNOWLEDGEBASE_ELEMENT,
            self.vault_path_service.knowledgebase_logicalpath(knowledgebase_folder_id)
        )

        print(f"Updating {SelectionType.KNOWLEDGEBASE_ELEMENT} selection in database for node: {self.vault_path_service.knowledgebase_logicalpath(knowledgebase_folder_id)}")

        self.app_state_repo.set_selected_knowledgebase_folder_id(knowledgebase_folder_id)
        self.app_state_repo.set_previously_selected_knowledgebase_folder_id(currently_selected_knowledgebase_folder_id)

        return True

    def get_selected_knowledgebase_folder(self) -> int:
        return self.app_state_repo.get_selected_knowledgebase_folder_id()

    def get_previously_selected_knowledgebase_folder_id(self) -> int:
        return self.app_state_repo.get_previously_selected_knowledgebase_folder_id()


    def revert_to_previous_knowledgebase_folder_selection(self) -> int | None:
        return self.revert_to_previous_selection(SelectionType.KNOWLEDGEBASE_ELEMENT)

    def set_selected_task_document(self, task_id:int, document_id:int):
        self.task_repo.set_scalar_where_id(
            field_name="selected_document_id",
            value=document_id,
            id=task_id
        )

    def get_selected_task_document(self, task_id:int):
        return self.task_repo.get_scalar_where_id(
            field="selected_document_id",
            id_value=task_id
        )

    def set_selected_knowledgebase_document(self, knowledgebase_folder_id:int, document_id:int):
        self.knowledgebase_repo.set_scalar_where_id(
            field_name="selected_document_id",
            value=document_id,
            id=knowledgebase_folder_id
        )

    def get_selected_knowledgebase_document(self, knowledgebase_folder_id:int):
        return self.knowledgebase_repo.get_scalar_where_id(
            field="selected_document_id",
            id_value=knowledgebase_folder_id
        )




    @staticmethod
    def _get_selection_column(selection_type: SelectionType) -> str:
        if selection_type == SelectionType.TASK_ELEMENT:
            return "selected_task_id"
        if selection_type == SelectionType.KNOWLEDGEBASE_ELEMENT:
            return "selected_knowledgebase_folder_id"
        raise ValueError(f"Unsupported selection type: {selection_type}")

    @staticmethod
    def _get_previous_selection_column(selection_type: SelectionType) -> str:
        if selection_type == SelectionType.TASK_ELEMENT:
            return "previously_selected_task_id"
        if selection_type == SelectionType.KNOWLEDGEBASE_ELEMENT:
            return "previously_selected_knowledgebase_folder_id"
        raise ValueError(f"Unsupported selection type: {selection_type}")

    def get_selection(self, selection_type: SelectionType, projection_id) -> int:
        selection_column = self._get_selection_column(selection_type)
        return self.domain_repo.get_scalar_where_id(
            selection_column,
            projection_id,
        )

    def set_selection(
        self,
        new_selected_id: int,
        selection_type: SelectionType,
        nodepath: str,
        domain_id: int | None = None,
    ) -> bool:
        selected_column = self._get_selection_column(selection_type)
        previous_column = self._get_previous_selection_column(selection_type)

        currently_selected_task_id = self.domain_repo.get_int_where_id(
            selected_column,
            domain_id,
        )

        if new_selected_id == currently_selected_task_id:
            self.logger.debug(
                "%s already selected for node: %s",
                selection_type,
                nodepath,
            )
            return False

        self.logger.debug(
            "Updating %s selection in database for node: %s",
            selection_type,
            nodepath,
        )

        self.domain_repo.set_int_where_id(
            field_name=selected_column,
            value=new_selected_id,
            id_value=domain_id,
        )

        self.domain_repo.set_int_where_id(
            field_name=previous_column,
            value=currently_selected_task_id,
            id_value=domain_id,
        )

        return True

    def revert_to_previous_selection(
        self,
        projection_id,
        selection_type: SelectionType,
    ) -> int | None:
        selected_column = self._get_selection_column(selection_type)
        previous_column = self._get_previous_selection_column(selection_type)

        selected_id = self.domain_repo.get_int_where_id(
            selected_column,
            projection_id,
        )

        previously_selected_id = self.domain_repo.get_int_where_id(
            previous_column,
            projection_id,
        )

        self.domain_repo.set_int_where_id(
            selected_column,
            previously_selected_id,
            projection_id,
        )

        self.domain_repo.set_int_where_id(
            previous_column,
            selected_id,
            projection_id,
        )

        return previously_selected_id

    def get_selected_domain(self):
        return self.app_state_repo.get_selected_domain_id()

