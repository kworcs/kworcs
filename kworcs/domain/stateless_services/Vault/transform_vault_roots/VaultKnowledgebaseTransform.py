from dataclasses import dataclass
from kworcs.domain.stateless_services.Vault.VaultRoot import VaultRoot
from kworcs.domain.stateless_services.Vault.VaultNodepathTransform import VaultNodepathTransform


@dataclass
class VaultKnowledgebaseTransform:
    vault_transform_nodepath: VaultNodepathTransform
    def execute(self, orig_logical_path, new_logical_path):
        for vault_root in [VaultRoot.KNOWLEDGEBASE]:
            self.vault_transform_nodepath.execute(
                vault_root, orig_logical_path, new_logical_path
            )
