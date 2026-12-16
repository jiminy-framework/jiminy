"""Terminal-facing interfaces (CLI and TUI) for JIMINY.

The real command-line and Textual user-interface code lives in this package;
the repository-root ``cli`` and ``tui`` packages are compatibility shims that
re-export the public names so existing imports and entry points keep working.
"""

from __future__ import annotations
