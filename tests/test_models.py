"""Test models module."""

from pathlib import Path

import pytest

from lateaftercommander.models import FileItem, FileType, TransferMode


class TestFileItem:
    """Test FileItem model."""

    def test_file_item_creation(self):
        """Test creating a file item."""
        item = FileItem(
            name="test.txt",
            path=Path("/tmp/test.txt"),
            file_type=FileType.FILE,
            size=1024
        )

        assert item.name == "test.txt"
        assert item.path == Path("/tmp/test.txt")
        assert item.is_file
        assert not item.is_directory
        assert item.size == 1024

    def test_directory_item(self):
        """Test directory file item."""
        item = FileItem(
            name="folder",
            path=Path("/tmp/folder"),
            file_type=FileType.DIRECTORY
        )

        assert item.is_directory
        assert not item.is_file
        assert item.icon == "📁"

    def test_file_icons(self):
        """Test file type icons."""
        # Image file
        img = FileItem("test.png", Path("test.png"), FileType.FILE)
        assert img.icon == "🖼️"

        # Video file
        vid = FileItem("test.mp4", Path("test.mp4"), FileType.FILE)
        assert vid.icon == "📹"

        # Audio file
        audio = FileItem("test.mp3", Path("test.mp3"), FileType.FILE)
        assert audio.icon == "🎵"

        # Archive file
        archive = FileItem("test.zip", Path("test.zip"), FileType.FILE)
        assert archive.icon == "📦"

        # Code file
        code = FileItem("test.py", Path("test.py"), FileType.FILE)
        assert code.icon == "📝"

        # Text file
        text = FileItem("test.txt", Path("test.txt"), FileType.FILE)
        assert text.icon == "📄"

    def test_size_display(self):
        """Test human-readable size display."""
        item = FileItem("test", Path("test"), FileType.FILE, size=512)
        assert item.size_display == "512.0 B"

        item.size = 1024
        assert item.size_display == "1.0 KB"

        item.size = 1024 * 1024
        assert item.size_display == "1.0 MB"

        item.size = 1024 * 1024 * 1024
        assert item.size_display == "1.0 GB"

    def test_selection_toggle(self):
        """Test selection toggling."""
        item = FileItem("test", Path("test"), FileType.FILE)
        assert not item.is_selected

        item.toggle_selection()
        assert item.is_selected

        item.toggle_selection()
        assert not item.is_selected


class TestTransferMode:
    """Test TransferMode enum."""

    def test_transfer_modes(self):
        """Test transfer mode properties."""
        local_mode = TransferMode.LOCAL
        assert local_mode.is_local
        assert not local_mode.is_remote

        remote_mode = TransferMode.REMOTE
        assert not remote_mode.is_local
        assert remote_mode.is_remote