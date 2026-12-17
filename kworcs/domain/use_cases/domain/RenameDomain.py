from dataclasses import dataclass

from kworcs.application.Events.publishers.DomainHierarchyChangedPublisher import DomainHierarchyChangedPublisher
from kworcs.domain.stateless_services.Obsidian.VaultPathService import VaultPathService
from kworcs.domain.stateless_services.Vault.transform_vault_roots.VaultDomainTransform import VaultDomainTransform
from kworcs.infrastructure.database.repositories.DomainRepo import DomainRepo


@dataclass(frozen=True)
class RenameDomain:
    domain_repo: DomainRepo
    vault_path_service: VaultPathService
    vault_transform_domain : VaultDomainTransform
    domain_hierarchy_changed_publisher: DomainHierarchyChangedPublisher

    def execute(self, domain_id, new_name):
        orig_logicalpath = self.domain_repo.get_node_path(domain_id)
        self.domain_repo.set_node_name(domain_id, new_name)
        new_logicalpath = self.domain_repo.get_node_path(domain_id)
        self.vault_transform_domain.execute(orig_logicalpath, new_logicalpath)
        self.domain_hierarchy_changed_publisher.publish()
