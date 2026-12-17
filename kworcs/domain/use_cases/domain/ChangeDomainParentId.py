from dataclasses import dataclass

from kworcs.application.Events.publishers.DomainHierarchyChangedPublisher import DomainHierarchyChangedPublisher
from kworcs.domain.stateless_services.Vault.transform_vault_roots.VaultDomainTransform import VaultDomainTransform
from kworcs.infrastructure.database.repositories.DomainRepo import DomainRepo


@dataclass(frozen=True)
class ChangeDomainParentId:
    domain_repo: DomainRepo
    domain_hierarchy_changed_publisher: DomainHierarchyChangedPublisher
    vault_transform_domain : VaultDomainTransform

    def execute(self, domain_ids, new_parent_id):
        for domain_id in domain_ids:
            orig_logicalpath = self.domain_repo.get_node_path(domain_id, join_str ="/")
            self.domain_repo.set_node_parent(domain_id, new_parent_id)
            new_logicalpath = self.domain_repo.get_node_path(domain_id, join_str="/")

            self.vault_transform_domain.execute(orig_logicalpath, new_logicalpath)

        self.domain_hierarchy_changed_publisher.publish()