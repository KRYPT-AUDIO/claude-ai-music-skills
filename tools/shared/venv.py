"""Locate the user-level plugin venv (~/.krypt-music/venv) cross-platform."""

import sys
from pathlib import Path


def venv_dir(home: Path | None = None) -> Path:
    """Return the plugin venv directory (~/.krypt-music/venv)."""
    return (home or Path.home()) / ".krypt-music" / "venv"


def venv_python(home: Path | None = None) -> Path:
    """Return the venv's Python interpreter path (platform-specific)."""
    d = venv_dir(home)
    if sys.platform == "win32":
        return d / "Scripts" / "python.exe"
    else:
        return d / "bin" / "python3"
