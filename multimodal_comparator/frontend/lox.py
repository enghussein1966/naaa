from __future__ import annotations

import sys
from pathlib import Path
from typing import Iterable

from scanner import Scanner


def run(source: str) -> None:
    scanner = Scanner(source)
    tokens = scanner.scan_tokens()
    for token in tokens:
        print(token)


def run_file(path: str) -> None:
    source = Path(path).read_text(encoding="utf-8")
    run(source)


def run_prompt() -> None:
    try:
        while True:
            line = input("lox> ")
            if not line:
                break
            run(line)
    except (EOFError, KeyboardInterrupt):
        print()


if __name__ == "__main__":
    if len(sys.argv) > 2:
        print("Usage: python lox.py [script]")
        sys.exit(64)
    elif len(sys.argv) == 2:
        run_file(sys.argv[1])
    else:
        run_prompt()
