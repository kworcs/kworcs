from abc import ABC, abstractmethod


class ApplicationHandler(ABC):

    @abstractmethod
    def launch(self, document):
        pass