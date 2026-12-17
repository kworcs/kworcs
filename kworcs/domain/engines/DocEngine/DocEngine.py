class DocEngine:
    #document_types =
    def discover(self, location):
        ...

    def register(self, document):
        ...

    def create(self, specification):
        ...

    # def open(self, document_id):
    #     ...

    def open_document(self, document):
        # 1. Resolve document type
        type_handler = self.document_types.get(
            document.document_type
        )

        # 2. Resolve document format
        format_handler = self.formats.get(
            document.document_format
        )

        # 3. Load document content
        content = format_handler.load(
            document.path
        )

        # 4. Apply document type behavior
        type_handler.on_open(
            document,
            content
        )

        # 5. Persist modifications
        format_handler.save(
            document.path,
            content
        )

        # 6. Launch external application
        self.applications.launch(document)

    def modify(self, document_id, operation):
        ...

    def get(self, document_id):
        ...

    def delete(self, document_id):
        ...




# # Not yet to implement
#
# class OdtContent(DocumentContent):
#
#     def __init__(self, odt_document):
#         self.document = odt_document
#
#     def add_heading(self, heading):
#
#         self.document.text.addElement(
#             create_odt_heading(
#                 heading.text,
#                 heading.level
#             )
#         )
#
#     def add_paragraph(self, text):
#
#         self.document.text.addElement(
#             create_odt_paragraph(text)
#         )
#
# class OdtFormatHandler(
#     DocumentFormatHandler
# ):
#
#     def load(self, path):
#
#         odt = load_odt(path)
#
#         return OdtContent(odt)
#
#     def save(self, path, content):
#
#         save_odt(
#             content.document,
#             path
#         )



