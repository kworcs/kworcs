from pathlib import Path
import yaml


class I18nValidationError(Exception):
    pass


def _flatten(data: dict, prefix: str = "") -> dict[str, object]:
    """
    Converts a nested dict into

        {"menu.file.open": "...", ...}

    """
    result = {}

    for key, value in data.items():
        path = f"{prefix}.{key}" if prefix else key

        if isinstance(value, dict):
            result.update(_flatten(value, path))
        else:
            result[path] = value

    return result


def validate_language(reference_file: Path, language_file: Path) -> None:
    """
    Validates one language against the reference language.

    Raises I18nValidationError if differences are found.
    """

    with reference_file.open(encoding="utf-8") as f:
        reference = yaml.safe_load(f)

    with language_file.open(encoding="utf-8") as f:
        language = yaml.safe_load(f)

    ref = _flatten(reference)
    lang = _flatten(language)

    errors = []

    missing = sorted(set(ref) - set(lang))
    extra = sorted(set(lang) - set(ref))

    if missing:
        errors.append("Missing keys:")
        errors.extend(f"  {k}" for k in missing)

    if extra:
        errors.append("Unexpected keys:")
        errors.extend(f"  {k}" for k in extra)

    for key in sorted(set(ref) & set(lang)):
        if type(ref[key]) is not type(lang[key]):
            errors.append(
                f"Type mismatch: {key}: "
                f"{type(ref[key]).__name__} != {type(lang[key]).__name__}"
            )

    if errors:
        raise I18nValidationError(
            f"{language_file.name} failed validation\n\n"
            + "\n".join(errors)
        )