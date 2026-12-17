from dataclasses import dataclass

from kworcs.application.Events.publishers.DomainHierarchyChangedPublisher import DomainHierarchyChangedPublisher
from kworcs.domain.stateless_services.Vault.transform_vault_roots.VaultDomainTransform import VaultDomainTransform
from kworcs.infrastructure.database.repositories.DomainRepo import DomainRepo


@dataclass(frozen=True)
class MoveDomainUp:
    vault_transform_domain : VaultDomainTransform
    domain_repo : DomainRepo
    domain_hierarchy_changed_publisher: DomainHierarchyChangedPublisher

    def execute(self, projection_id):
        orig_logicalpath = self.domain_repo.get_node_path(projection_id, join_str ="/")
        parent_id = self.domain_repo.get_parent_id(projection_id)
        if parent_id is None: return # node is already root level, nowhere to go
        grand_parent_id = self.domain_repo.get_parent_id(parent_id)
        self.domain_repo.set_node_parent(projection_id, grand_parent_id)
        new_logicalpath = self.domain_repo.get_node_path(projection_id, join_str="/")
        self.vault_transform_domain.execute(orig_logicalpath, new_logicalpath)
        self.domain_hierarchy_changed_publisher.publish()