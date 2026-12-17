from dataclasses import dataclass

from kworcs.application.Events.publishers.DomainHierarchyChangedPublisher import DomainHierarchyChangedPublisher
from kworcs.infrastructure.database.repositories.DomainRepo import DomainRepo


@dataclass(frozen=True)
class DeleteDomain:
    domain_repo : DomainRepo
    domain_hierarchy_changed_publisher : DomainHierarchyChangedPublisher

    def execute(self, domain_id: int):
        self.domain_repo.delete_records_by_id([domain_id])
        self.domain_hierarchy_changed_publisher.publish()