class ApplicationManager:
    APPLICATION_HANDLERS = {
        "OBSIDIAN": ObsidianApplication
    }

    def __init__(self, handlers):
        self.handlers = handlers

    def launch(self, document):
        handler = self.get_handler(document)
        handler.launch(document)

    def get_handler(self, document):
        ...