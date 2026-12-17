from typing import Iterable

Ids = int | Iterable[int]

def normalize_ids(ids: Ids) -> list[int]:
    if isinstance(ids, int):
        return [ids]
    return list(ids)