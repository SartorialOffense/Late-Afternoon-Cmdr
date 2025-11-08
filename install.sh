#!/bin/bash
# Installation script for LateAfterCommander

echo "🚀 Installing LateAfterCommander..."
echo "=================================="
echo

# Check if uv is installed
if ! command -v uv &> /dev/null; then
    echo "❌ Error: 'uv' is not installed."
    echo "Please install uv first: https://github.com/astral-sh/uv"
    exit 1
fi

# Create virtual environment with Python 3.12
echo "📦 Creating virtual environment..."
uv venv --python 3.12

# Install the package
echo "📦 Installing dependencies..."
uv pip install -e .

# Install development dependencies
echo "📦 Installing development dependencies..."
uv pip install -e ".[dev]"

echo
echo "✨ Installation complete!"
echo
echo "You can now run the test script:"
echo "  uv run python test_app.py"
echo
echo "And launch the application in test mode:"
echo "  uv run lac --test-mode --source /tmp/lac_test/source --destination /tmp/lac_test/destination"
echo
echo "Or use the demo script:"
echo "  ./demo.sh"