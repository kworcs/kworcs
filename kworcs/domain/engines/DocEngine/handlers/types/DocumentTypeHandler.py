# ---------------------------------------------------------------------------------------------------------------------
# The Document Type layer
# ---------------------------------------------------------------------------------------------------------------------
class DocumentTypeHandler(ABC):

    @abstractmethod
    def on_create(self, document):
        pass

    @abstractmethod
    def on_open(self, document, content):
        pass