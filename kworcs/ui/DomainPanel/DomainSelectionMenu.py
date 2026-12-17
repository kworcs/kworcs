import tkinter as tk

from kworcs.infrastructure.database.repositories.ReadModelService import ReadModelService


class DomainSelectionMenu:

    def __init__(
            self,
            read_model_service: ReadModelService,
    ):
        self.read_model_service = read_model_service

    def create(
            self,
            parent_menu: tk.Menu,
            on_domain_selected,
    ) -> tk.Menu:

        domain_menu = tk.Menu(
            parent_menu,
            tearoff=False,
        )

        domain_tree = self.read_model_service.get_domain_hierarchy()

        if domain_tree:
            for node in domain_tree:
                self._add_domain_node_menu(
                    domain_menu,
                    node,
                    on_domain_selected,
                )

        return domain_menu

    def _add_domain_node_menu(
            self,
            menu,
            node,
            on_domain_selected,
    ):
        if node.children:

            submenu = tk.Menu(
                menu,
                tearoff=False,
            )

            submenu.add_command(
                label=node.name,
                command=lambda domain_id=node.id:
                    on_domain_selected(domain_id),
            )

            submenu.add_separator()

            for child in node.children:
                self._add_domain_node_menu(
                    submenu,
                    child,
                    on_domain_selected,
                )

            menu.add_cascade(
                label=node.name,
                menu=submenu,
            )

        else:

            menu.add_command(
                label=node.name,
                command=lambda domain_id=node.id:
                    on_domain_selected(domain_id),
            )