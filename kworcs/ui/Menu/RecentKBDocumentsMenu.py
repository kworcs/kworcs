from dataclasses import dataclass
from functools import partial
import tkinter as tk

from kworcs.application.i18n.Localizer import AppLocalizer
from kworcs.domain.stateless_services.DocumentManagement.KnowledgebaseDocumentService import \
    KnowledgebaseDocumentService
from kworcs.domain.stateless_services.Obsidian.VaultPathService import VaultPathService
from kworcs.infrastructure.database.repositories.KnowledgebaseDocumentOwnershipRepo import \
    KnowledgebaseDocumentOwnershipRepo
from kworcs.interface_adapters.interface_adapters import KB_CTL__RecentDocumentsMenu__OpenSpecifiedDocument_04

@dataclass
class RecentKBDocumentsMenu:
    parent: tk.Menu

    app_localizer: AppLocalizer
    knowledgebase_document_service: KnowledgebaseDocumentService
    vault_path_service: VaultPathService
    ownership_repo: KnowledgebaseDocumentOwnershipRepo
    kb_ctl__recentdocumentsmenu__openspecifieddocument_04: KB_CTL__RecentDocumentsMenu__OpenSpecifiedDocument_04

    def __post_init__(self):
        self.menu = tk.Menu(self.parent, tearoff=False)
        self.parent.add_cascade(
            label=self.app_localizer.t("menu.recent_kb_documents.title"),
            menu=self.menu
        )

    def refresh(self) -> None:
        self.menu.delete(0, tk.END)
        documentDTOs = self.knowledgebase_document_service.get_recently_opened_documents()
        for document in documentDTOs:
            knowledgebase_folder_id = self.ownership_repo.get_knowledgebase_folder_id(document.id)
            menu_item_label = str(
                self.vault_path_service.knowledgebase_vaultpath(knowledgebase_folder_id) / document.filename
            )
            menu_item_label = menu_item_label.replace("/", " / ")
            self.menu.add_command(
                label=menu_item_label,
                command=partial(
                    self.kb_ctl__recentdocumentsmenu__openspecifieddocument_04.controller,
                    knowledgebase_folder_id, document.id,
                )
            )
