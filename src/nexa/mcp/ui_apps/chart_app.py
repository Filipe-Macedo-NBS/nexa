from __future__ import annotations

from typing import Any


def chart_stub(rows: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "ui_app": "chart",
        "title": "Mock Analytics Chart",
        "rows": rows,
    }

