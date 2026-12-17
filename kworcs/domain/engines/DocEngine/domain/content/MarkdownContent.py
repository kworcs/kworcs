class MarkdownContent(DocumentContent):

    def __init__(self, text=""):
        self.text = text

    def add_heading(self, heading):

        prefix = "#" * heading.level

        self.text += (
            f"\n\n{prefix} {heading.text}\n"
        )

    def add_paragraph(self, text):

        self.text += f"\n\n{text}\n"