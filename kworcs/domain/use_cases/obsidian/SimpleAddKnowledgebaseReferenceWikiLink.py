from dataclasses import dataclass

from kworcs.domain.use_cases.obsidian.AddKnowledgebaseWikiLink import AddKnowledgebaseWikiLink


@dataclass(frozen=True)
class SimpleAddKnowledgebaseReferenceWikiLink:
    add_knowledgebase_folder_wiki_link : AddKnowledgebaseWikiLink

    def execute(
        self,
        document_knowledgebase_folder_id,
        referenced_knowledgebase_folder_id
    ):
        self.add_knowledgebase_folder_wiki_link.execute(
            document_knowledgebase_folder_id=document_knowledgebase_folder_id,
            document_filename="Reference.md",
            referenced_knowledgebase_folder_id=referenced_knowledgebase_folder_id,
            reference_filename="Reference.md",
            text_before_reference="\nSee ",
            text_after_reference=".\n"
        )