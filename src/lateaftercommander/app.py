"""Main TUI application for LateAfterCommander."""

import asyncio
from pathlib import Path
from typing import Optional

from textual import on
from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, Vertical
from textual.widgets import Footer

from .cli import Config
from .local import LocalTransfer
from .models import TransferMode
from .widgets import FileBrowser, Header, StatusBar
from .widgets.file_tree import FileSelectionChanged


class LateAfterCommanderApp(App[None]):
    """Main application class."""

    CSS = """
    Screen {
        background: $surface;
    }

    #main-container {
        height: 1fr;
        margin: 0;
    }

    #panels-container {
        height: 1fr;
    }
    """

    BINDINGS = [
        Binding("q", "quit", "Quit", priority=True),
        Binding("c", "copy", "Copy", show=True),
        Binding("r", "refresh", "Refresh", show=True),
        Binding("a", "select_all", "Select All", show=True),
        Binding("n", "select_none", "Clear Selection", show=True),
        Binding("backspace", "navigate_up", "Parent Dir", show=True),
        Binding("tab", "switch_panel", "Switch Panel", show=True),
        Binding("h", "help", "Help", show=True),
    ]

    def __init__(self, config: Config):
        """Initialize application with configuration.

        Args:
            config: Application configuration
        """
        super().__init__()
        self.config = config
        self.transfer_handler: Optional[LocalTransfer] = None
        self.current_panel = "source"  # Track which panel is active

        # Set application title
        self.title = "🚀 LateAfterCommander"
        self.sub_title = f"Mode: {'Test' if config.test_mode else 'Remote'}"

    def compose(self) -> ComposeResult:
        """Compose the application layout."""
        # Header
        yield Header(mode="Test" if self.config.test_mode else "Remote")

        # Main container
        with Vertical(id="main-container"):
            # File browser panels
            with Horizontal(id="panels-container"):
                yield FileBrowser(
                    title="📂 Source",
                    path=self.config.source,
                    is_source=True,
                    allow_multiple_selection=True,
                    id="source-panel"
                )
                yield FileBrowser(
                    title="📂 Destination",
                    path=self.config.destination,
                    is_source=False,
                    allow_multiple_selection=False,
                    id="destination-panel"
                )

            # Status bar
            yield StatusBar()

        # Footer with key bindings
        yield Footer()

    async def on_mount(self) -> None:
        """Called when application is mounted."""
        # Initialize transfer handler
        if self.config.mode == TransferMode.LOCAL:
            self.transfer_handler = LocalTransfer(progress_callback=self.update_progress)
        else:
            # TODO: Initialize SSH transfer handler
            self.transfer_handler = LocalTransfer(progress_callback=self.update_progress)

        # Update initial status
        self.update_status("✅ Ready")

    def update_progress(self, message: str, progress: float) -> None:
        """Update progress display.

        Args:
            message: Progress message
            progress: Progress percentage (0-100)
        """
        status_bar = self.query_one(StatusBar)
        status_bar.update_status(f"{message} ({progress:.1f}%)")

    def update_status(self, message: str) -> None:
        """Update status message.

        Args:
            message: Status message
        """
        # Update header status
        header = self.query_one(Header)
        header.update_status(message)

        # Update status bar
        status_bar = self.query_one(StatusBar)
        status_bar.update_status(message)

    @on(FileSelectionChanged)
    def on_file_selection_changed(self, event: FileSelectionChanged) -> None:
        """Handle file selection changes.

        Args:
            event: File selection change event
        """
        # Update status bar with selection info
        source_panel = self.query_one("#source-panel", FileBrowser)
        selected_items = source_panel.get_selected_items()

        # Calculate total size
        total_size = sum(item.size for item in selected_items)

        # Update status bar
        status_bar = self.query_one(StatusBar)
        status_bar.update_selection(len(selected_items), total_size)

        # Enable/disable copy button
        status_bar.set_copy_enabled(len(selected_items) > 0)

    def action_quit(self) -> None:
        """Quit the application."""
        self.exit()

    async def action_copy(self) -> None:
        """Execute copy operation."""
        if not self.transfer_handler:
            self.update_status("❌ Transfer handler not initialized")
            return

        # Get selected items
        source_panel = self.query_one("#source-panel", FileBrowser)
        selected_items = source_panel.get_selected_items()

        if not selected_items:
            self.update_status("⚠️ No items selected")
            return

        # Get destination path
        dest_panel = self.query_one("#destination-panel", FileBrowser)
        dest_path = dest_panel.get_selected_path()

        if not dest_path:
            self.update_status("⚠️ No destination selected")
            return

        # Update status
        self.update_status("📋 Copying...")

        # Perform copy operation in background
        try:
            # Run copy in thread pool to avoid blocking
            loop = asyncio.get_event_loop()
            success, message = await loop.run_in_executor(
                None,
                self.transfer_handler.copy_items,
                selected_items,
                dest_path,
                False  # Don't overwrite by default
            )

            # Update status
            self.update_status(message)

            # Refresh destination panel if successful
            if success:
                dest_panel.refresh_directory()
                source_panel.clear_selection()

        except Exception as e:
            self.update_status(f"❌ Error: {e}")

    def action_refresh(self) -> None:
        """Refresh current panel."""
        self.update_status("🔄 Refreshing...")

        if self.current_panel == "source":
            panel = self.query_one("#source-panel", FileBrowser)
        else:
            panel = self.query_one("#destination-panel", FileBrowser)

        panel.refresh_directory()
        self.update_status("✅ Ready")

    def action_select_all(self) -> None:
        """Select all items in source panel."""
        source_panel = self.query_one("#source-panel", FileBrowser)
        source_panel.select_all()

    def action_select_none(self) -> None:
        """Clear selection in source panel."""
        source_panel = self.query_one("#source-panel", FileBrowser)
        source_panel.clear_selection()

    def action_navigate_up(self) -> None:
        """Navigate to parent directory in current panel."""
        if self.current_panel == "source":
            panel = self.query_one("#source-panel", FileBrowser)
        else:
            panel = self.query_one("#destination-panel", FileBrowser)

        panel.navigate_up()

    def action_switch_panel(self) -> None:
        """Switch between source and destination panels."""
        # Toggle current panel
        self.current_panel = "destination" if self.current_panel == "source" else "source"

        # Update visual indicator (you could add highlighting here)
        if self.current_panel == "source":
            self.query_one("#source-panel").focus()
        else:
            self.query_one("#destination-panel").focus()

    def action_help(self) -> None:
        """Show help information."""
        help_text = """
🚀 LateAfterCommander - Help

Keyboard Shortcuts:
  Tab         - Switch between panels
  Space       - Toggle file/folder selection
  Enter       - Enter directory
  Backspace   - Go to parent directory
  c           - Copy selected items
  r           - Refresh current panel
  a           - Select all items
  n           - Clear selection
  h           - Show this help
  q / Ctrl+C  - Quit application

Tips:
  • Select files in the left panel
  • Choose destination folder in the right panel
  • Press 'c' to copy selected items
"""
        self.notify(help_text, title="Help", timeout=10)