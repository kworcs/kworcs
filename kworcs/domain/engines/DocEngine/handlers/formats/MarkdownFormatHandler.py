from kworcs.domain.engines.DocEngine.domain.content.MarkdownContent import MarkdownContent
from kworcs.domain.engines.DocEngine.handlers.formats.DocumentFormatHandler import DocumentFormatHandler


class MarkdownFormatHandler(
    DocumentFormatHandler
):

    def load(self, path):

        text = path.read_text(
            encoding="utf-8"
        )

        return MarkdownContent(text)

    def save(self, path, content):

        path.write_text(
            content.text,
            encoding="utf-8"
        )
