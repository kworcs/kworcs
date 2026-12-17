# class DocumentContent(ABC):
#
#     @abstractmethod
#     def add_heading(self, heading: Heading):
#         pass
#
#     @abstractmethod
#     def add_paragraph(self, text: str):
#         pass

class DocumentContent:

    def add_heading(self, heading):
        ...

    def add_paragraph(self, paragraph):
        ...

    def add_table(self, table):
        ...

    def add_list(self, items):
        ...