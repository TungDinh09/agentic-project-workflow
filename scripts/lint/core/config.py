"""Constants shared by the whole tool."""
from pathlib import Path

# scripts/lint/core/config.py -> three levels up is the repository root.
ROOT = Path(__file__).resolve().parents[3]

# Folders skipped during recursive traversal. `raw/` holds original PDFs and source
# code that must not be edited. A file named on the command line is still checked.
SKIP_DIRS = frozenset({".git", "node_modules", "raw", ".claude"})

IMAGE_EXTENSIONS = frozenset({".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp", ".bmp"})
