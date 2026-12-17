from dataclasses import dataclass
from kworcs.domain.stateless_services.Vault.VaultRoot import VaultRoot
from kworcs.domain.stateless_services.Vault.VaultNodepathTransform import VaultNodepathTransform

@dataclass
class VaultTaskTransform:
    vault_transform_nodepath: VaultNodepathTransform
    def execute(self, orig_logicalpath, new_logicalpath):
        for vault_root in [VaultRoot.TASK_ACTIVE, VaultRoot.TASK_COMPLETED]:
            self.vault_transform_nodepath.execute(
                vault_root, orig_logicalpath, new_logicalpath
            )
