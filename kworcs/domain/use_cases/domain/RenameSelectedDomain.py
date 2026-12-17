from dataclasses import dataclass

from kworcs.domain.use_case_facades.AppQuery import AppQuery
from kworcs.domain.use_cases.domain.RenameDomain import RenameDomain


@dataclass(frozen=True)
class RenameSelectedDomain:
    app_query : AppQuery
    rename_domain : RenameDomain

    def execute(self, new_name):
        domain_id = self.app_query.get_selected_domain_id()
        self.rename_domain.execute(domain_id, new_name)

