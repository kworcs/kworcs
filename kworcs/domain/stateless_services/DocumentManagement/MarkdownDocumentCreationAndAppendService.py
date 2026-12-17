from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
import os
from kworcs.domain.stateless_services.Obsidian.VaultPathService import VaultPathService
from kworcs.domain.use_case_facades.AppQuery import AppQuery
from kworcs.infrastructure.config.AppConfig import AppConfig


@dataclass(frozen=True)
class MarkdownDocumentCreationAndAppendService:
    config : AppConfig
    vault_path_service : VaultPathService
    app_query: AppQuery

    def create_or_append_workbook_file(self, filepath: Path, task_name: str):
        filepath.parent.mkdir(parents=True, exist_ok=True)
        section_hash = int(self.config.workbook_entry_title_hash_indent) * "#"
        section_header = (
            f"{section_hash} "
            f"{datetime.now().strftime('%A %d %B, %Y, %H:%M')}\n"
        )
        if not filepath.exists():
            filepath.parent.mkdir(parents=True, exist_ok=True)
            with open(filepath, "w", encoding="utf-8") as file:
                file.write(f"{task_name.upper()}\n")
                file.write(section_header)
            return filepath
        with open(filepath, "r", encoding="utf-8") as file: content = file.read()
        if not content.strip(): content = f"{task_name.upper()}\n"
        # Protect the first line
        lines = content.splitlines(keepends=True)
        if lines: title = lines[0]
        else: title = f"{task_name.upper()}\n"
        body = "".join(lines[1:])
        if self.config.obsidian_document_edit_location == "head":
            new_content = title + section_header + "\n" + body
        else:
            new_content = title + body + section_header + "\n"
        tmp_path = f"{filepath}.tmp"
        with open(tmp_path, "w", encoding="utf-8") as file: file.write(new_content)
        os.replace(tmp_path, filepath)
        return filepath

    def create_or_append_journal_file(self, filepath: Path, task_name: str):
        return self.create_or_append_workbook_file(filepath, task_name)

    def create_reference_file(self, filepath: Path, task_name, is_knowledge_basedocument=False):
        filepath.parent.mkdir(parents=True, exist_ok=True)
        if not filepath.exists():
            with open(filepath, "w", encoding="utf-8") as f:
                if not is_knowledge_basedocument:
                    f.write(f"{task_name.upper()}\n")

