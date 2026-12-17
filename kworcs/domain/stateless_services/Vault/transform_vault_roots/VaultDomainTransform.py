from dataclasses import dataclass
from kworcs.domain.stateless_services.Vault.VaultRoot import VaultRoot
from kworcs.domain.stateless_services.Vault.VaultNodepathTransform import VaultNodepathTransform


@dataclass
class VaultDomainTransform:
    vault_transform_nodepath: VaultNodepathTransform
    def execute(self, orig_logicalpath, new_logicalpath):
        for root in [VaultRoot.TASK_ACTIVE, VaultRoot.TASK_COMPLETED]:
            self.vault_transform_nodepath.execute(
                root, orig_logicalpath, new_logicalpath
            )