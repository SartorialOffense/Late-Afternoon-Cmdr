# 🚀 LateAfterCommander

A modern TUI (Terminal User Interface) application for rapid file transfer with a dual-panel file browser. Built with Python 3.12+ and Textual.

## Features

- 📁 Dual-panel file browser interface
- 🔄 Unified copy operation for local and remote transfers
- 🧪 Test mode for local file operations
- 🔐 SSH key-based authentication for remote transfers
- 📊 Real-time transfer progress tracking
- ⌨️ Keyboard shortcuts for efficient navigation

## Installation

```bash
# Using uv (recommended)
uv pip install -e .

# Or using pip
pip install -e .
```

## Usage

### Test Mode (Local-to-Local)
```bash
lateaftercommander --test-mode --source /path/to/source --destination /path/to/destination
```

### Remote Mode (SCP)
```bash
lateaftercommander \
    --key ~/.ssh/id_rsa \
    --user username \
    --host remote.server.com \
    --source /local/directory \
    --destination /remote/directory
```

### Short Alias
```bash
lac --test-mode --source ~/Documents --destination ~/Backup
```

## Keyboard Shortcuts

- `Tab` - Switch between panels
- `Space` - Toggle file/folder selection
- `Enter` - Enter directory / Execute copy
- `Backspace` - Go to parent directory
- `c` - Copy selected items
- `r` - Refresh current panel
- `a` - Select all
- `n` - Select none
- `q` / `Ctrl+C` - Quit application
- `h` - Show help

## Development

```bash
# Clone the repository
git clone <repository-url>
cd lateaftercommander

# Install with development dependencies
uv pip install -e ".[dev]"

# Run tests
pytest

# Run type checking
mypy src/

# Run linter
ruff check src/
```

## License

MIT