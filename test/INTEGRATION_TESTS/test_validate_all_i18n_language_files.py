from pathlib import Path

from kworcs.application.i18n.validate_i18n_language_file import validate_language


def test_all_languages_validate():

    i18n = Path("kworcs/application/i18n")

    reference = i18n / "English.yml"

    for file in i18n.glob("*.yml"):
        if file.name == "en.yml":
            continue
        validate_language(reference, file)