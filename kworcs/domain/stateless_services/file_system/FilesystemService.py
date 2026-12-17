from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path
import os
import shutil


@dataclass
class FilesystemService(ABC):
    @property
    @abstractmethod
    def allowed_root(self) -> Path:
        pass

    def _validate_path(self, path: Path) -> Path:
        if path is None:
            raise ValueError("Path must not be None")

        path = Path(path).resolve()
        root = Path(self.allowed_root).resolve()

        if not path.is_relative_to(root):
            raise PermissionError(
                f"Filesystem operation denied: "
                f"'{path}' is outside permitted filesystem root "
                f"'{root}'"
            )
        # if not path.exists():
        #     raise FileNotFoundError(path)
        return path

    def _validate_not_root(self, path: Path) -> None:
        if path == Path(self.allowed_root).resolve():
            raise PermissionError(
                "Filesystem operation denied: "
                "the filesystem root itself cannot be modified"
            )

    def delete_file(self, path: Path) -> None:
        path = self._validate_path(path)
        self._validate_not_root(path)

        if not path.is_file():
            # self.logger.debug(f"File does not exist: {path}")
            return
            # raise FileNotFoundError(
            #     f"File does not exist: {path}"
            # )

        os.remove(path)

    def delete_directory(self, path: Path) -> None:
        path = self._validate_path(path)
        self._validate_not_root(path)

        if not path.is_dir():
            # self.logger.debug(f"Directory does not exist: {path}")
            return
            # raise FileNotFoundError(
            #     f"Directory does not exist: {path}"
            # )

        shutil.rmtree(path)

    def create_directory(self, path: Path) -> None:
        path = self._validate_path(path)
        self._validate_not_root(path)

        os.makedirs(path, exist_ok=True)

    def move(self, source: Path, destination: Path) -> None:
        source = self._validate_path(source)
        destination = self._validate_path(destination)

        self._validate_not_root(source)
        self._validate_not_root(destination)

        if not source.exists():
            # self.logger.debug(f"in move, source {source} does not exist, returning")
            return

        shutil.move(source, destination)

    def rename(self, source: Path, new_name: str) -> Path:
        source = self._validate_path(source)
        self._validate_not_root(source)

        if not source.exists():
            return

        if not new_name:
            raise ValueError("New name must not be empty")

        destination = self._validate_path(source.parent / new_name)
        self._validate_not_root(destination)

        os.rename(source, destination)

        return destination

    def rename_path(self, source: Path, destination: Path) -> Path:
        source = self._validate_path(source)
        self._validate_not_root(source)

        if not source.exists():
            return

        if destination.exists():
            return

        self._validate_not_root(destination)

        if not destination.parent.exists():
            os.makedirs(destination.parent)

        os.rename(source, destination)

        return destination

    def append(self, filepath: Path, text: str):
        filepath = self._validate_path(filepath)
        if os.path.exists(filepath):
            with open(filepath, "a", encoding="utf-8") as file:
                file.write(text)
        return self

    def create_file(self, path: Path) -> Path:
        path = self._validate_path(path)
        self._validate_not_root(path)

        path.parent.mkdir(parents=True, exist_ok=True)

        # Exclusive creation: raises FileExistsError if the file already exists.
        with open(path, "x", encoding="utf-8"):
            pass

        return path