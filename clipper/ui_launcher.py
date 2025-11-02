"""Console script that launches the Streamlit UI."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path


def main(argv: list[str] | None = None) -> None:
    args = sys.argv[1:] if argv is None else argv
    script_path = Path(__file__).resolve().parent / "ui_app.py"

    command = [sys.executable, "-m", "streamlit", "run", str(script_path), *args]
    raise SystemExit(subprocess.call(command))


if __name__ == "__main__":  # pragma: no cover
    main()
