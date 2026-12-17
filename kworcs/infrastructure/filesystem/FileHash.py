import os.path
from hashlib import sha256
from pathlib import Path


def sha256_file(filepath: Path) -> str:
    hasher = sha256()

    if not os.path.exists(filepath): return None

    with filepath.open("rb") as f:
        while chunk := f.read(8192):
            hasher.update(chunk)

    hexdigest = hasher.hexdigest()
    return hexdigest