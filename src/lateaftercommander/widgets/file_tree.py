"""File tree widget for displaying and selecting files."""

from pathlib import Path
from typing import Optional

from textual import on
from textual.message import Message
from textual.widgets import Tree
from textual.widgets.tree import TreeNode

from ..models import FileItem, FileType


class FileSelectionChanged(Message):
    """Message emitted when file selection changes."""

    def __init__(self, selected_items: list[FileItem]) -> None:
        super().__init__()
        self.selected_items = selected_items


class FileTree(Tree[FileItem]):
    """Tree widget for displaying files with selection support."""

    DEFAULT_CSS = """
    FileTree {
        width: 1fr;
        height: 1fr;
        padding: 0 1;
    }

    FileTree > .tree--cursor {
        background: $boost;
    }

    FileTree > .tree--highlight {
        text-style: bold;
    }
    """

    def __init__(
        self,
        label: str,
        path: Path,
        allow_multiple_selection: bool = True,
        id: Optional[str] = None,
    ) -> None:
        """Initialize file tree.

        Args:
            label: Label for the tree root
            path: Initial path to display
            allow_multiple_selection: Whether to allow multiple selections
            id: Widget ID
        """
        super().__init__(label, id=id)
        self.current_path = path
        self.allow_multiple_selection = allow_multiple_selection
        self.selected_items: list[FileItem] = []
        self.show_root = False
        self.guide_depth = 3

    async def on_mount(self) -> None:
        """Called when widget is mounted."""
        await self.load_directory(self.current_path)

    async def load_directory(self, path: Path) -> None:
        """Load directory contents into the tree.

        Args:
            path: Directory path to load
        """
        self.clear()
        self.current_path = path

        # Update root label
        self.label = f"📂 {path.name or str(path)}"

        try:
            # Get directory contents
            items = []
            for item_path in sorted(path.iterdir()):
                if item_path.name.startswith('.'):
                    continue  # Skip hidden files by default

                file_type = (
                    FileType.DIRECTORY if item_path.is_dir()
                    else FileType.SYMLINK if item_path.is_symlink()
                    else FileType.FILE
                )

                file_item = FileItem(
                    name=item_path.name,
                    path=item_path,
                    file_type=file_type,
                    size=item_path.stat().st_size if item_path.is_file() else 0,
                )

                items.append(file_item)

            # Sort: directories first, then files
            items.sort(key=lambda x: (not x.is_directory, x.name.lower()))

            # Add items to tree
            for item in items:
                self._add_item_to_tree(self.root, item)

        except PermissionError:
            self.root.add_leaf("❌ Permission Denied")
        except Exception as e:
            self.root.add_leaf(f"❌ Error: {e}")

    def _add_item_to_tree(self, parent_node: TreeNode[FileItem], item: FileItem) -> TreeNode[FileItem]:
        """Add a file item to the tree.

        Args:
            parent_node: Parent tree node
            item: File item to add

        Returns:
            Created tree node
        """
        label = self._format_item_label(item)

        if item.is_directory:
            node = parent_node.add(label, data=item, expand=False)
            # Add placeholder for lazy loading
            node.add_leaf("⏳ Loading...")
        else:
            node = parent_node.add_leaf(label, data=item)

        return node

    def _format_item_label(self, item: FileItem) -> str:
        """Format item label with selection indicator.

        Args:
            item: File item

        Returns:
            Formatted label
        """
        selection = "[✓]" if item.is_selected else "[ ]" if self.allow_multiple_selection else ""
        return f"{selection} {item.icon} {item.name}"

    @on(Tree.NodeSelected)
    def on_node_selected(self, event: Tree.NodeSelected[FileItem]) -> None:
        """Handle node selection.

        Args:
            event: Node selection event
        """
        node = event.node
        if node.data is None:
            return

        item = node.data

        # Handle directory expansion
        if item.is_directory and not item.is_expanded:
            # Clear placeholder
            node.remove_children()
            # Load directory contents
            try:
                for child_path in sorted(item.path.iterdir()):
                    if child_path.name.startswith('.'):
                        continue

                    child_type = (
                        FileType.DIRECTORY if child_path.is_dir()
                        else FileType.SYMLINK if child_path.is_symlink()
                        else FileType.FILE
                    )

                    child_item = FileItem(
                        name=child_path.name,
                        path=child_path,
                        file_type=child_type,
                        size=child_path.stat().st_size if child_path.is_file() else 0,
                    )

                    self._add_item_to_tree(node, child_item)

                item.is_expanded = True
                node.expand()
            except PermissionError:
                node.add_leaf("❌ Permission Denied")
            except Exception as e:
                node.add_leaf(f"❌ Error: {e}")

        # Handle selection toggle
        if self.allow_multiple_selection:
            item.toggle_selection()
            node.label = self._format_item_label(item)

            # Update selected items list
            if item.is_selected:
                if item not in self.selected_items:
                    self.selected_items.append(item)
            else:
                if item in self.selected_items:
                    self.selected_items.remove(item)

            # Emit selection change event
            self.post_message(FileSelectionChanged(self.selected_items.copy()))
        else:
            # Single selection mode (for destination panel)
            if item.is_directory:
                # Clear previous selections
                for selected_item in self.selected_items:
                    selected_item.is_selected = False

                # Select this directory
                item.is_selected = True
                self.selected_items = [item]

                # Update display
                self._refresh_tree()

                # Emit selection change event
                self.post_message(FileSelectionChanged([item]))

    def _refresh_tree(self) -> None:
        """Refresh tree display to show selection changes."""
        for node in self.root.walk_children():
            if node.data:
                node.label = self._format_item_label(node.data)

    def navigate_up(self) -> None:
        """Navigate to parent directory."""
        parent = self.current_path.parent
        if parent != self.current_path:
            self.app.call_from_thread(self.load_directory, parent)

    def get_selected_items(self) -> list[FileItem]:
        """Get list of selected items.

        Returns:
            List of selected file items
        """
        return self.selected_items.copy()

    def clear_selection(self) -> None:
        """Clear all selections."""
        for item in self.selected_items:
            item.is_selected = False
        self.selected_items.clear()
        self._refresh_tree()
        self.post_message(FileSelectionChanged([]))

    def select_all(self) -> None:
        """Select all items (only if multiple selection allowed)."""
        if not self.allow_multiple_selection:
            return

        self.selected_items.clear()
        for node in self.root.walk_children():
            if node.data and not node.data.is_directory:
                node.data.is_selected = True
                self.selected_items.append(node.data)

        self._refresh_tree()
        self.post_message(FileSelectionChanged(self.selected_items.copy()))