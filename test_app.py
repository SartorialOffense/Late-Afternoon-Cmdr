#!/usr/bin/env python3
"""Test script for LateAfterCommander."""

from pathlib import Path

# Create test directories in /tmp for consistency
test_dir = Path("/tmp/lac_test")
source_dir = test_dir / "source"
dest_dir = test_dir / "destination"

# Create directories
source_dir.mkdir(parents=True, exist_ok=True)
dest_dir.mkdir(parents=True, exist_ok=True)

# Create some test files
(source_dir / "test_file1.txt").write_text("This is test file 1")
(source_dir / "test_file2.txt").write_text("This is test file 2")
(source_dir / "test_image.png").write_text("Fake image content")

# Create subdirectory with files
sub_dir = source_dir / "documents"
sub_dir.mkdir(exist_ok=True)
(sub_dir / "doc1.md").write_text("# Document 1")
(sub_dir / "doc2.md").write_text("# Document 2")

print("🚀 LateAfterCommander - Test Setup Complete")
print("=" * 50)
print(f"Source directory: {source_dir}")
print(f"Destination directory: {dest_dir}")
print()
print("Files created in source:")
for file in source_dir.rglob("*"):
    if file.is_file():
        print(f"  - {file.relative_to(source_dir)}")
print()
print("To test the application, run:")
print(f"  lateaftercommander --test-mode --source {source_dir} --destination {dest_dir}")
print("Or with the short alias:")
print(f"  lac --test-mode --source {source_dir} --destination {dest_dir}")
print()
print("Keyboard shortcuts:")
print("  Tab    - Switch between panels")
print("  Space  - Select/deselect files")
print("  c      - Copy selected files")
print("  r      - Refresh current panel")
print("  q      - Quit application")
print("  h      - Show help")