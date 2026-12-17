import re
from pathlib import Path

import yaml

from kworcs.infrastructure.config.AppConfig import AppConfig


class DialectTransformer:

    def __init__(self, dialect: str):
        self._phrase_rules = None
        self.dialect = dialect

        if self.dialect:

            rules = self.load_dialect(self.dialect)

            if rules:

                phrases = rules.get("phrases", {})
                words = rules.get("words", {})

                # Compile phrase regexes longest-first so that
                # "Aufgabe abschließen" wins over "Aufgabe".
                self._phrase_rules = [
                    (
                        re.compile(re.escape(source)),
                        replacement,
                    )
                    for source, replacement in sorted(
                        phrases.items(),
                        key=lambda item: len(item[0]),
                        reverse=True,
                    )
                ]

                # Compile whole-word replacements.
                self._word_rules = [
                    (
                        re.compile(rf"\b{re.escape(source)}\b"),
                        replacement,
                    )
                    for source, replacement in words.items()
                ]

    def load_dialect(self, dialect: str):
        if dialect:
            self.dialect = dialect
            path = Path(__file__).parent / f"{dialect}.yml"

            with open(path, encoding="utf-8") as f:
                return yaml.safe_load(f)

    def transform(self, text: str) -> str:
        if self.dialect:
            if self._phrase_rules:
                # Replace phrases first.
                for pattern, replacement in self._phrase_rules:
                    text = pattern.sub(replacement, text)

                # Then replace individual words.
                for pattern, replacement in self._word_rules:
                    text = pattern.sub(replacement, text)

                return text
