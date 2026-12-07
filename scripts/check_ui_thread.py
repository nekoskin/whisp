#!/usr/bin/env python3
"""Guard against freezing the window.

A synchronous #[tauri::command] runs on the UI thread. Anything it waits for --
a mutex that connect/disconnect holds, a process, a broadcast to other windows --
stops the window from repainting, and Windows reports the app as not responding.

So every command is declared async, which runs it off the UI thread.
"""

import re
import sys
from pathlib import Path


def commands(text):
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if line.strip() != "#[tauri::command]":
            continue
        j = i + 1
        while j < len(lines) and lines[j].strip().startswith("#["):
            j += 1
        if j < len(lines):
            m = re.match(r"(?:pub )?(async )?fn (\w+)", lines[j].strip())
            if m:
                yield j + 1, m.group(2), bool(m.group(1))


def main():
    root = Path(__file__).resolve().parent.parent
    failures = []
    for path in (root / "src-tauri" / "src").rglob("*.rs"):
        text = path.read_text(encoding="utf-8", errors="replace")
        for lineno, name, is_async in commands(text):
            if not is_async:
                failures.append(f"{path.relative_to(root)}:{lineno}: {name} is synchronous")

    if failures:
        print("A tauri command runs on the UI thread unless it is async:\n")
        for f in failures:
            print("  " + f)
        print("\nDeclare the command async.")
        return 1

    print("ok: every tauri command is async")
    return 0


if __name__ == "__main__":
    sys.exit(main())
