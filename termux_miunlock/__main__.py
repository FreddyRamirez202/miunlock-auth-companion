"""Allow running the CLI via `python3 -m termux_miunlock`."""

from __future__ import annotations

from .cli import main

if __name__ == "__main__":
    raise SystemExit(main())
