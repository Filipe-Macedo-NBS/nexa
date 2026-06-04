from __future__ import annotations

from typing import Any


def table_stub(rows: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "ui_app": "table",
        "title": "Mock Analytics Table",
        "rows": rows,
    }

