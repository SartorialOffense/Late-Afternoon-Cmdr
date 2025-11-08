"""Test local file transfer operations."""

import tempfile
from pathlib import Path

import pytest

from lateaftercommander.local import LocalTransfer
from lateaftercommander.models import FileItem, FileType


class TestLocalTransfer:
    """Test local file transfer operations."""

    def setup_method(self):
        """Set up test directories."""
        self.temp_dir = Path(tempfile.mkdtemp())
        self.source_dir = self.temp_dir / "source"
        self.dest_dir = self.temp_dir / "dest"

        self.source_dir.mkdir()
        self.dest_dir.mkdir()

    def teardown_method(self):
        """Clean up test directories."""
        import shutil
        if self.temp_dir.exists():
            shutil.rmtree(self.temp_dir)

    def test_copy_single_file(self):
        """Test copying a single file."""
        # Create test file
        test_file = self.source_dir / "test.txt"
        test_file.write_text("test content")

        # Create file item
        item = FileItem(
            name="test.txt",
            path=test_file,
            file_type=FileType.FILE,
            size=test_file.stat().st_size
        )

        # Perform transfer
        transfer = LocalTransfer()
        success, message = transfer.copy_items([item], self.dest_dir)

        # Verify
        assert success
        assert "Successfully copied" in message
        assert (self.dest_dir / "test.txt").exists()
        assert (self.dest_dir / "test.txt").read_text() == "test content"

    def test_copy_directory(self):
        """Test copying a directory with contents."""
        # Create test directory structure
        test_dir = self.source_dir / "folder"
        test_dir.mkdir()
        (test_dir / "file1.txt").write_text("content1")
        (test_dir / "file2.txt").write_text("content2")

        # Create directory item
        item = FileItem(
            name="folder",
            path=test_dir,
            file_type=FileType.DIRECTORY
        )

        # Perform transfer
        transfer = LocalTransfer()
        success, message = transfer.copy_items([item], self.dest_dir)

        # Verify
        assert success
        assert "Successfully copied" in message
        assert (self.dest_dir / "folder").exists()
        assert (self.dest_dir / "folder" / "file1.txt").exists()
        assert (self.dest_dir / "folder" / "file2.txt").exists()

    def test_copy_multiple_items(self):
        """Test copying multiple files and directories."""
        # Create test items
        file1 = self.source_dir / "file1.txt"
        file1.write_text("content1")

        file2 = self.source_dir / "file2.txt"
        file2.write_text("content2")

        items = [
            FileItem("file1.txt", file1, FileType.FILE, file1.stat().st_size),
            FileItem("file2.txt", file2, FileType.FILE, file2.stat().st_size),
        ]

        # Perform transfer
        transfer = LocalTransfer()
        success, message = transfer.copy_items(items, self.dest_dir)

        # Verify
        assert success
        assert "2 item(s)" in message
        assert (self.dest_dir / "file1.txt").exists()
        assert (self.dest_dir / "file2.txt").exists()

    def test_copy_with_progress_callback(self):
        """Test copy operation with progress callback."""
        # Create test file
        test_file = self.source_dir / "test.txt"
        test_file.write_text("test content" * 100)

        item = FileItem(
            name="test.txt",
            path=test_file,
            file_type=FileType.FILE,
            size=test_file.stat().st_size
        )

        # Track progress
        progress_updates = []

        def progress_callback(message: str, percentage: float):
            progress_updates.append((message, percentage))

        # Perform transfer
        transfer = LocalTransfer(progress_callback=progress_callback)
        success, _ = transfer.copy_items([item], self.dest_dir)

        # Verify
        assert success
        assert len(progress_updates) > 0
        assert any("Copying" in msg for msg, _ in progress_updates)

    def test_copy_with_existing_file_no_overwrite(self):
        """Test copying when file exists without overwrite."""
        # Create source and destination files
        test_file = self.source_dir / "test.txt"
        test_file.write_text("source content")

        dest_file = self.dest_dir / "test.txt"
        dest_file.write_text("existing content")

        item = FileItem(
            name="test.txt",
            path=test_file,
            file_type=FileType.FILE,
            size=test_file.stat().st_size
        )

        # Perform transfer
        transfer = LocalTransfer()
        success, message = transfer.copy_items([item], self.dest_dir, overwrite=False)

        # Verify
        assert not success
        assert "File exists" in message or "already exists" in message
        assert dest_file.read_text() == "existing content"  # Original content unchanged