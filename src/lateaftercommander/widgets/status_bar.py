"""Status bar widget with action buttons and information display."""

from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import Button, Static


class StatusBar(Static):
    """Status bar with action buttons and information display."""

    DEFAULT_CSS = """
    StatusBar {
        height: 4;
        background: $panel;
        border-top: solid $primary;
        dock: bottom;
        padding: 0 1;
    }

    StatusBar .buttons {
        height: 3;
        align: center middle;
    }

    StatusBar Button {
        margin: 0 1;
        min-width: 12;
    }

    StatusBar .copy-button {
        background: $success;
    }

    StatusBar .copy-button:hover {
        background: $success-darken-1;
    }

    StatusBar .refresh-button {
        background: $primary;
    }

    StatusBar .cancel-button {
        background: $error;
    }

    StatusBar .info {
        height: 1;
        align: center middle;
        color: $text-muted;
    }

    StatusBar .selection-info {
        text-align: left;
        width: 50%;
    }

    StatusBar .status-info {
        text-align: right;
        width: 50%;
    }
    """

    def __init__(self) -> None:
        """Initialize status bar."""
        super().__init__()
        self.selected_count = 0
        self.selected_size = 0

    def compose(self) -> ComposeResult:
        """Compose the status bar layout."""
        with Vertical():
            with Horizontal(classes="buttons"):
                yield Button("📋 Copy →", id="copy-button", classes="copy-button")
                yield Button("🔄 Refresh", id="refresh-button", classes="refresh-button")
                yield Button("❌ Cancel", id="cancel-button", classes="cancel-button")
            with Horizontal(classes="info"):
                yield Static(
                    "Selected: 0 items (0 B)",
                    id="selection-info",
                    classes="selection-info"
                )
                yield Static(
                    "Status: ✅ Ready",
                    id="status-message",
                    classes="status-info"
                )

    def update_selection(self, count: int, size: int) -> None:
        """Update selection information."""
        self.selected_count = count
        self.selected_size = size

        # Format size
        size_str = self._format_size(size)

        # Update display
        info_widget = self.query_one("#selection-info", Static)
        items_text = "item" if count == 1 else "items"
        info_widget.update(f"Selected: {count} {items_text} ({size_str})")

    def update_status(self, message: str) -> None:
        """Update status message."""
        status_widget = self.query_one("#status-message", Static)
        status_widget.update(f"Status: {message}")

    def set_copy_enabled(self, enabled: bool) -> None:
        """Enable or disable the copy button."""
        copy_button = self.query_one("#copy-button", Button)
        copy_button.disabled = not enabled

    def _format_size(self, size: int) -> str:
        """Format size in human-readable format."""
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if size < 1024.0:
                return f"{size:.1f} {unit}"
            size /= 1024.0
        return f"{size:.1f} PB"