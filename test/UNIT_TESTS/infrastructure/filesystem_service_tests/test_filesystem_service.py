from pathlib import Path

import pytest

from kworcs.domain.stateless_services.file_system.FilesystemService import (
    FilesystemService,
)
from kworcs.domain.stateless_services.DocumentManagement.VaultFilesystemService import VaultFilesystemService
from kworcs.domain.stateless_services.file_system.TimeboxDocumentStateFilesystemService import \
    TimeboxDocumentStateFilesystemService


class TestFilesystemService:

    class ServiceStub(FilesystemService):
        def __init__(self, root: Path):
            self.root = root

        @property
        def allowed_root(self) -> Path:
            return self.root

    @pytest.fixture
    def filesystem(self, tmp_path):
        return self.ServiceStub(tmp_path)

 # Base FilesystemService tests

    def test_delete_file(self, filesystem):
        file = filesystem.root / "test.txt"
        file.write_text("test")

        filesystem.delete_file(file)

        assert not file.exists()

    def test_delete_directory(self, filesystem):
        directory = filesystem.root / "test"
        directory.mkdir()
        (directory / "file.txt").write_text("test")

        filesystem.delete_directory(directory)

        assert not directory.exists()

    def test_move(self, filesystem):
        source = filesystem.root / "source.txt"
        destination = filesystem.root / "destination.txt"
        source.write_text("test")

        filesystem.move(source, destination)

        assert not source.exists()
        assert destination.read_text() == "test"

    def test_rename(self, filesystem):
        source = filesystem.root / "source.txt"
        source.write_text("test")

        destination = filesystem.rename(source, "renamed.txt")

        assert not source.exists()
        assert destination == filesystem.root / "renamed.txt"
        assert destination.read_text() == "test"

    # the security contract

    def test_rejects_none_path(self, filesystem):
        with pytest.raises(ValueError, match="Path must not be None"):
            filesystem.delete_file(None)

    def test_rejects_path_outside_root(self, filesystem, tmp_path):
        outside = tmp_path.parent / "outside.txt"
        outside.write_text("test")

        with pytest.raises(PermissionError):
            filesystem.delete_file(outside)

    def test_rejects_directory_outside_root(self, filesystem, tmp_path):
        outside = tmp_path.parent / "outside"
        outside.mkdir()

        with pytest.raises(PermissionError):
            filesystem.delete_directory(outside)

    def test_rejects_move_source_outside_root(self, filesystem, tmp_path):
        outside = tmp_path.parent / "outside.txt"
        outside.write_text("test")

        destination = filesystem.root / "destination.txt"

        with pytest.raises(PermissionError):
            filesystem.move(outside, destination)

    def test_rejects_move_destination_outside_root(self, filesystem, tmp_path):
        source = filesystem.root / "source.txt"
        source.write_text("test")

        destination = tmp_path.parent / "destination.txt"

        with pytest.raises(PermissionError):
            filesystem.move(source, destination)

    # test the root itself

    def test_cannot_delete_root(self, filesystem):
        with pytest.raises(PermissionError):
            filesystem.delete_directory(filesystem.root)

    def test_cannot_move_root(self, filesystem):
        destination = filesystem.root / "new_root"

        with pytest.raises(PermissionError):
            filesystem.move(filesystem.root, destination)

    def test_cannot_rename_root(self, filesystem):
        with pytest.raises(PermissionError):
            filesystem.rename(filesystem.root, "renamed")


    # Missing-file behaviour

    # def test_delete_file_requires_existing_file(self, filesystem):
    #     path = filesystem.root / "missing.txt"
    #
    #     with pytest.raises(FileNotFoundError):
    #         filesystem.delete_file(path)
    #
    # def test_delete_directory_requires_existing_directory(self, filesystem):
    #     path = filesystem.root / "missing"
    #
    #     with pytest.raises(FileNotFoundError):
    #         filesystem.delete_directory(path)
    #
    # def test_move_requires_existing_source(self, filesystem):
    #     source = filesystem.root / "missing.txt"
    #     destination = filesystem.root / "destination.txt"
    #
    #     with pytest.raises(FileNotFoundError):
    #         filesystem.move(source, destination)
    #
    # def test_rename_requires_existing_source(self, filesystem):
    #     source = filesystem.root / "missing.txt"
    #
    #     with pytest.raises(FileNotFoundError):
    #         filesystem.rename(source, "renamed.txt")

    def test_rename_rejects_empty_name(self, filesystem):
        source = filesystem.root / "source.txt"
        source.write_text("test")

        with pytest.raises(ValueError, match="New name must not be empty"):
            filesystem.rename(source, "")


# Test the two concrete services very lightly

class TestVaultFilesystemService:

    def test_allowed_root(self, tmp_path):
        service = VaultFilesystemService(tmp_path)

        assert service.allowed_root == tmp_path.resolve()

    def test_rejects_none(self):
        with pytest.raises(ValueError):
            VaultFilesystemService(None)

class TestTimeboxDocumentStateFilesystemService:

    def test_allowed_root(self, tmp_path):
        service = TimeboxDocumentStateFilesystemService(tmp_path)

        assert service.allowed_root == tmp_path.resolve()

    def test_rejects_none(self):
        with pytest.raises(ValueError):
            TimeboxDocumentStateFilesystemService(None)

