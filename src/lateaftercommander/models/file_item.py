"""File item model for representing files and directories."""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, auto
from pathlib import Path
from typing import Optional


class FileType(Enum):
    """Enumeration for file types."""

    DIRECTORY = auto()
    FILE = auto()
    SYMLINK = auto()


@dataclass
class FileItem:
    """Represents a file or directory in the file browser."""

    name: str
    path: Path
    file_type: FileType
    size: int = 0
    modified_time: Optional[datetime] = None
    is_selected: bool = False
    is_expanded: bool = False
    children: list["FileItem"] = field(default_factory=list)
    permissions: Optional[str] = None
    owner: Optional[str] = None
    group: Optional[str] = None

    @property
    def is_directory(self) -> bool:
        """Check if item is a directory."""
        return self.file_type == FileType.DIRECTORY

    @property
    def is_file(self) -> bool:
        """Check if item is a regular file."""
        return self.file_type == FileType.FILE

    @property
    def icon(self) -> str:
        """Get icon for file type."""
        if self.is_directory:
            return "📁" if not self.is_expanded else "📂"

        # Determine file icon based on extension
        ext = self.path.suffix.lower()

        # Images
        if ext in {'.png', '.jpg', '.jpeg', '.gif', '.bmp', '.svg', '.ico', '.webp'}:
            return "🖼️"
        # Videos
        elif ext in {'.mp4', '.avi', '.mkv', '.mov', '.wmv', '.flv', '.webm'}:
            return "📹"
        # Audio
        elif ext in {'.mp3', '.wav', '.flac', '.aac', '.ogg', '.wma', '.m4a'}:
            return "🎵"
        # Archives
        elif ext in {'.zip', '.tar', '.gz', '.bz2', '.rar', '.7z', '.xz'}:
            return "📦"
        # Code
        elif ext in {'.py', '.js', '.ts', '.java', '.cpp', '.c', '.h', '.go', '.rs'}:
            return "📝"
        # Documents
        elif ext in {'.pdf', '.doc', '.docx', '.xls', '.xlsx', '.ppt', '.pptx'}:
            return "📄"
        # Configuration
        elif ext in {'.json', '.yaml', '.yml', '.toml', '.ini', '.conf', '.cfg'}:
            return "⚙️"
        # Text
        elif ext in {'.txt', '.md', '.rst', '.log'}:
            return "📄"
        else:
            return "📄"

    @property
    def size_display(self) -> str:
        """Get human-readable size display."""
        if self.is_directory:
            return ""

        size = self.size
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if size < 1024.0:
                return f"{size:.1f} {unit}"
            size /= 1024.0
        return f"{size:.1f} PB"

    @property
    def modified_display(self) -> str:
        """Get human-readable modified time display."""
        if not self.modified_time:
            return ""

        now = datetime.now()
        diff = now - self.modified_time

        if diff.days == 0:
            return self.modified_time.strftime("%H:%M")
        elif diff.days < 7:
            return self.modified_time.strftime("%a %H:%M")
        elif diff.days < 365:
            return self.modified_time.strftime("%b %d")
        else:
            return self.modified_time.strftime("%Y-%m-%d")

    def toggle_selection(self) -> None:
        """Toggle selection state."""
        self.is_selected = not self.is_selected

    def toggle_expansion(self) -> None:
        """Toggle expansion state for directories."""
        if self.is_directory:
            self.is_expanded = not self.is_expanded