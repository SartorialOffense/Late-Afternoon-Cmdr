"""File browser widget combining tree view with additional controls."""

from pathlib import Path
from typing import Optional

from textual.app import ComposeResult
from textual.containers import Vertical
from textual.widgets import Label, Static

from ..models import FileItem
from .file_tree import FileTree


class FileBrowser(Vertical):
    """File browser panel with tree view and path display."""

    DEFAULT_CSS = """
    FileBrowser {
        width: 1fr;
        height: 1fr;
        border: solid $primary;
        padding: 0;
    }

    FileBrowser .panel-header {
        height: 3;
        background: $boost;
        padding: 1;
        border-bottom: solid $primary;
    }

    FileBrowser .panel-title {
        text-style: bold;
        text-align: center;
    }

    FileBrowser .panel-path {
        color: $text-muted;
        text-align: center;
    }

    FileBrowser .panel-content {
        height: 1fr;
        overflow-y: auto;
    }

    FileBrowser .panel-footer {
        height: 2;
        background: $panel;
        padding: 0 1;
        border-top: solid $border;
    }

    FileBrowser.source {
        border: solid $success;
    }

    FileBrowser.destination {
        border: solid $warning;
    }
    """

    def __init__(
        self,
        title: str,
        path: Path,
        is_source: bool = True,
        allow_multiple_selection: bool = True,
        id: Optional[str] = None,
    ) -> None:
        """Initialize file browser.

        Args:
            title: Panel title
            path: Initial directory path
            is_source: Whether this is the source panel
            allow_multiple_selection: Whether to allow multiple selections
            id: Widget ID
        """
        super().__init__(id=id, classes="source" if is_source else "destination")
        self.title = title
        self.current_path = path
        self.is_source = is_source
        self.allow_multiple_selection = allow_multiple_selection
        self.selected_items: list[FileItem] = []

    def compose(self) -> ComposeResult:
        """Compose the file browser layout."""
        with Vertical(classes="panel-header"):
            yield Label(self.title, classes="panel-title")
            yield Static(str(self.current_path), classes="panel-path", id=f"{self.id}-path")

        with Vertical(classes="panel-content"):
            yield FileTree(
                label=self.title,
                path=self.current_path,
                allow_multiple_selection=self.allow_multiple_selection,
                id=f"{self.id}-tree"
            )

        if self.is_source:
            footer_text = "Space: Select | Enter: Open | Backspace: Up"
        else:
            footer_text = "📍 Select a destination folder"

        yield Static(footer_text, classes="panel-footer", id=f"{self.id}-footer")

    async def on_mount(self) -> None:
        """Called when widget is mounted."""
        # Update path display
        self.update_path_display()

    def update_path_display(self) -> None:
        """Update the path display."""
        path_widget = self.query_one(f"#{self.id}-path", Static)
        path_str = str(self.current_path)

        # Truncate long paths
        max_len = 40
        if len(path_str) > max_len:
            path_str = "..." + path_str[-(max_len - 3):]

        path_widget.update(path_str)

    def get_file_tree(self) -> FileTree:
        """Get the file tree widget.

        Returns:
            File tree widget
        """
        return self.query_one(f"#{self.id}-tree", FileTree)

    def get_selected_items(self) -> list[FileItem]:
        """Get selected items.

        Returns:
            List of selected file items
        """
        tree = self.get_file_tree()
        return tree.get_selected_items()

    def get_selected_path(self) -> Optional[Path]:
        """Get the selected destination path (for destination panel).

        Returns:
            Selected path or None
        """
        items = self.get_selected_items()
        if items and items[0].is_directory:
            return items[0].path
        return self.current_path

    def navigate_to(self, path: Path) -> None:
        """Navigate to a specific path.

        Args:
            path: Path to navigate to
        """
        self.current_path = path
        tree = self.get_file_tree()
        self.app.call_from_thread(tree.load_directory, path)
        self.update_path_display()

    def navigate_up(self) -> None:
        """Navigate to parent directory."""
        parent = self.current_path.parent
        if parent != self.current_path:
            self.navigate_to(parent)

    def refresh_directory(self) -> None:
        """Refresh current directory."""
        tree = self.get_file_tree()
        self.app.call_from_thread(tree.load_directory, self.current_path)

    def clear_selection(self) -> None:
        """Clear all selections."""
        tree = self.get_file_tree()
        tree.clear_selection()

    def select_all(self) -> None:
        """Select all items (source panel only)."""
        if self.is_source:
            tree = self.get_file_tree()
            tree.select_all()

    def update_footer(self, text: str) -> None:
        """Update footer text.

        Args:
            text: New footer text
        """
        footer = self.query_one(f"#{self.id}-footer", Static)
        footer.update(text)