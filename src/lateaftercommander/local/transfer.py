"""Local file transfer operations."""

import shutil
from pathlib import Path
from typing import Callable, Optional

from ..models import FileItem


class LocalTransfer:
    """Handle local file system transfers."""

    def __init__(self, progress_callback: Optional[Callable[[str, float], None]] = None):
        """Initialize local transfer handler.

        Args:
            progress_callback: Callback for progress updates (message, percentage)
        """
        self.progress_callback = progress_callback
        self.total_size = 0
        self.transferred_size = 0
        self.current_file = ""
        self.cancelled = False

    def copy_items(
        self,
        items: list[FileItem],
        destination: Path,
        overwrite: bool = False
    ) -> tuple[bool, str]:
        """Copy selected items to destination.

        Args:
            items: List of items to copy
            destination: Destination directory
            overwrite: Whether to overwrite existing files

        Returns:
            Tuple of (success, message)
        """
        self.cancelled = False
        self.total_size = self._calculate_total_size(items)
        self.transferred_size = 0

        try:
            # Ensure destination exists
            destination.mkdir(parents=True, exist_ok=True)

            # Copy each item
            for item in items:
                if self.cancelled:
                    return False, "❌ Transfer cancelled"

                if item.is_directory:
                    self._copy_directory(item.path, destination, overwrite)
                else:
                    self._copy_file(item.path, destination, overwrite)

            return True, f"✨ Successfully copied {len(items)} item(s)"

        except PermissionError as e:
            return False, f"❌ Permission denied: {e}"
        except FileExistsError as e:
            return False, f"❌ File exists: {e}"
        except Exception as e:
            return False, f"❌ Error: {e}"

    def _copy_file(self, source: Path, dest_dir: Path, overwrite: bool) -> None:
        """Copy a single file.

        Args:
            source: Source file path
            dest_dir: Destination directory
            overwrite: Whether to overwrite existing files
        """
        dest_path = dest_dir / source.name
        self.current_file = source.name

        # Check if file exists
        if dest_path.exists() and not overwrite:
            raise FileExistsError(f"File already exists: {dest_path}")

        # Report progress
        if self.progress_callback:
            progress = (self.transferred_size / self.total_size * 100) if self.total_size > 0 else 0
            self.progress_callback(f"📋 Copying: {self.current_file}", progress)

        # Copy file
        shutil.copy2(source, dest_path)

        # Update transferred size
        self.transferred_size += source.stat().st_size

        # Report completion
        if self.progress_callback:
            progress = (self.transferred_size / self.total_size * 100) if self.total_size > 0 else 0
            self.progress_callback(f"✓ Copied: {self.current_file}", progress)

    def _copy_directory(self, source: Path, dest_dir: Path, overwrite: bool) -> None:
        """Copy a directory recursively.

        Args:
            source: Source directory path
            dest_dir: Destination directory
            overwrite: Whether to overwrite existing files
        """
        dest_path = dest_dir / source.name

        # Check if directory exists
        if dest_path.exists() and not overwrite:
            raise FileExistsError(f"Directory already exists: {dest_path}")

        # Report progress
        if self.progress_callback:
            self.progress_callback(f"📁 Copying directory: {source.name}", 0)

        # Copy directory
        if dest_path.exists():
            # Merge with existing directory
            for item in source.iterdir():
                if self.cancelled:
                    break

                if item.is_dir():
                    self._copy_directory(item, dest_path, overwrite)
                else:
                    self._copy_file(item, dest_path, overwrite)
        else:
            # Copy entire directory tree
            def copy_function(src: str, dst: str) -> None:
                """Custom copy function with progress tracking."""
                if self.cancelled:
                    raise InterruptedError("Transfer cancelled")

                src_path = Path(src)
                if src_path.is_file():
                    self.current_file = src_path.name
                    if self.progress_callback:
                        progress = (self.transferred_size / self.total_size * 100) if self.total_size > 0 else 0
                        self.progress_callback(f"📋 Copying: {self.current_file}", progress)

                    shutil.copy2(src, dst)
                    self.transferred_size += src_path.stat().st_size

            shutil.copytree(
                source,
                dest_path,
                copy_function=copy_function,
                dirs_exist_ok=overwrite
            )

    def _calculate_total_size(self, items: list[FileItem]) -> int:
        """Calculate total size of items to transfer.

        Args:
            items: List of items

        Returns:
            Total size in bytes
        """
        total = 0
        for item in items:
            if item.is_directory:
                total += self._get_directory_size(item.path)
            else:
                total += item.size
        return total

    def _get_directory_size(self, path: Path) -> int:
        """Get total size of directory.

        Args:
            path: Directory path

        Returns:
            Total size in bytes
        """
        total = 0
        try:
            for item in path.rglob("*"):
                if item.is_file():
                    total += item.stat().st_size
        except (PermissionError, OSError):
            pass
        return total

    def cancel(self) -> None:
        """Cancel the current transfer."""
        self.cancelled = True