#!/bin/bash
# Demo script for LateAfterCommander

echo "🚀 LateAfterCommander Demo"
echo "========================="
echo
echo "This demo will launch the application in test mode with pre-configured test directories."
echo
echo "Instructions:"
echo "  1. Use Tab to switch between panels"
echo "  2. Use Space to select files in the left panel"
echo "  3. Navigate to a folder in the right panel"
echo "  4. Press 'c' to copy selected files"
echo "  5. Press 'q' to quit"
echo
echo "Press Enter to continue..."
read

# Run the test setup using uv
uv run python test_app.py

echo
echo "Launching LateAfterCommander..."
echo

# Launch the application using uv
uv run lac --test-mode \
    --source /tmp/lac_test/source \
    --destination /tmp/lac_test/destination