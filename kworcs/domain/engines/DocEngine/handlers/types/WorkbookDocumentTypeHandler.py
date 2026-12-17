from kworcs.domain.engines.DocEngine.handlers.types.DocumentTypeHandler import DocumentTypeHandler


class WorkbookDocumentTypeHandler(
    DocumentTypeHandler
):

    def on_open(self, document, content):

        heading = Heading(
            text=datetime.now().strftime(
                "%Y-%m-%d %H:%M"
            ),
            level=2
        )

        content.add_heading(heading)