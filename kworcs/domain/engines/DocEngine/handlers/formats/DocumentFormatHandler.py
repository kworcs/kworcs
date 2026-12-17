class DocumentFormatHandler(ABC):

    @abstractmethod
    def load(self, path) -> DocumentContent:
        pass

    @abstractmethod
    def save(self, path, content):
        pass