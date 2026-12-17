from dataclasses import dataclass

from kworcs.application.Events.publishers.DomainSelectionChangedPublisher import DomainSelectionChangedPublisher
#from kworcs.application.Events.publishers.DomainHierarchyChangedPublisher import DomainHierarchyChangedPublisher
from kworcs.infrastructure.database.repositories.AppStateRepo import AppStateRepo


@dataclass(frozen=True)
class SetSelectedDomain:
    app_state_repo : AppStateRepo
 #   domain_hierarchy_changed_publisher: DomainHierarchyChangedPublisher
    domain_selection_changed_publisher: DomainSelectionChangedPublisher
    def execute(self, domain_id):
        self.app_state_repo.set_selected_domain_id(domain_id)
        #self.domain_hierarchy_changed_publisher.publish()
        self.domain_selection_changed_publisher.publish(domain_id)

