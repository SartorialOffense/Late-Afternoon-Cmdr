"""Remote file transfer operations via SCP."""

from pathlib import Path
from typing import Callable, Optional

from scp import SCPClient

from ..models import FileItem, FileType
from .connection import SSHConnection


class RemoteTransfer:
    """Handle remote file transfers via SCP."""

    def __init__(
        self,
        connection: SSHConnection,
        progress_callback: Optional[Callable[[str, float], None]] = None
    ):
        """Initialize remote transfer handler.

        Args:
            connection: SSH connection
            progress_callback: Callback for progress updates (message, percentage)
        """
        self.connection = connection
        self.progress_callback = progress_callback
        self.total_size = 0
        self.transferred_size = 0
        self.cancelled = False

    def copy_items(
        self,
        items: list[FileItem],
        destination: str,
        is_upload: bool = True
    ) -> tuple[bool, str]:
        """Copy items to/from remote destination.

        Args:
            items: List of items to copy
            destination: Remote destination path
            is_upload: True for upload, False for download

        Returns:
            Tuple of (success, message)
        """
        if not self.connection.is_connected():
            return False, "❌ Not connected to remote host"

        self.cancelled = False
        direction = "upload" if is_upload else "download"

        try:
            # Create SCP client with progress tracking
            def progress(filename: bytes, size: int, sent: int) -> None:
                """Track transfer progress."""
                if self.cancelled:
                    raise InterruptedError("Transfer cancelled")

                percent = (sent / size * 100) if size > 0 else 0
                file_str = filename.decode() if isinstance(filename, bytes) else str(filename)

                if self.progress_callback:
                    self.progress_callback(
                        f"📋 {direction.capitalize()}: {Path(file_str).name}",
                        percent
                    )

            with SCPClient(self.connection.client.get_transport(), progress=progress) as scp:
                for item in items:
                    if self.cancelled:
                        return False, f"❌ {direction.capitalize()} cancelled"

                    if is_upload:
                        # Upload to remote
                        scp.put(
                            str(item.path),
                            destination,
                            recursive=item.is_directory
                        )
                    else:
                        # Download from remote
                        remote_path = f"{destination}/{item.name}"
                        scp.get(
                            remote_path,
                            str(Path.cwd()),
                            recursive=item.is_directory
                        )

            return True, f"✨ Successfully {direction}ed {len(items)} item(s)"

        except Exception as e:
            return False, f"❌ {direction.capitalize()} failed: {e}"

    def list_remote_directory(self, path: str) -> list[FileItem]:
        """List contents of remote directory.

        Args:
            path: Remote directory path

        Returns:
            List of file items
        """
        if not self.connection.is_connected():
            raise ConnectionError("Not connected to remote host")

        if not self.connection.sftp:
            raise ConnectionError("SFTP client not initialized")

        items = []
        try:
            # List directory contents
            for attr in self.connection.sftp.listdir_attr(path):
                item_path = Path(path) / attr.filename

                # Determine file type
                if attr.st_mode & 0o040000:  # Is directory
                    file_type = FileType.DIRECTORY
                elif attr.st_mode & 0o120000:  # Is symlink
                    file_type = FileType.SYMLINK
                else:
                    file_type = FileType.FILE

                item = FileItem(
                    name=attr.filename,
                    path=item_path,
                    file_type=file_type,
                    size=attr.st_size,
                )
                items.append(item)

        except Exception as e:
            raise IOError(f"Failed to list remote directory: {e}")

        return items

    def cancel(self) -> None:
        """Cancel the current transfer."""
        self.cancelled = True