"""Header widget for LateAfterCommander."""

from textual.app import ComposeResult
from textual.containers import Horizontal
from textual.widgets import Static


class Header(Static):
    """Header widget displaying application title and status."""

    DEFAULT_CSS = """
    Header {
        height: 3;
        background: $boost;
        color: $text;
        padding: 1;
        dock: top;
    }

    Header .title {
        text-align: center;
        text-style: bold;
        width: 1fr;
    }

    Header .status {
        text-align: right;
        width: auto;
    }

    Header .mode {
        text-align: left;
        width: auto;
    }
    """

    def __init__(self, mode: str = "Test") -> None:
        """Initialize header with mode indicator."""
        super().__init__()
        self.mode = mode

    def compose(self) -> ComposeResult:
        """Compose the header layout."""
        with Horizontal():
            yield Static(f"Mode: {self.mode}", classes="mode")
            yield Static("🚀 LateAfterCommander 📁", classes="title")
            yield Static("✅ Ready", classes="status", id="header-status")

    def update_status(self, status: str) -> None:
        """Update the status display."""
        status_widget = self.query_one("#header-status", Static)
        status_widget.update(status)

    def update_mode(self, mode: str) -> None:
        """Update the mode display."""
        self.mode = mode
        mode_widget = self.query_one(".mode", Static)
        mode_widget.update(f"Mode: {mode}")