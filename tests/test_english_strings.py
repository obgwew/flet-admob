"""The library is general purpose: everything it shows or raises is English."""
from __future__ import annotations

import ast
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / "src" / "flet_admob"


def test_no_arabic_text_in_library_source():
    found = []
    for path in SOURCE.rglob("*.py"):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                if any("\u0600" <= ch <= "\u06ff" for ch in node.value):
                    found.append(f"{path.name}:{node.lineno}")
    assert not found, found
