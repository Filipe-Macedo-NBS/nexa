from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

from nexa.contracts.data_result import DataResultMetadata


@dataclass(frozen=True)
class AnalyticsResponse:
    answer: str
    source: str | None
    ui_app: str
    data: list[dict[str, Any]] = field(default_factory=list)
    metadata: DataResultMetadata | None = None
    clarification_needed: bool = False

    def to_dict(self) -> dict[str, Any]:
        return {
            "answer": self.answer,
            "source": self.source,
            "ui_app": self.ui_app,
            "data": self.data,
            "metadata": asdict(self.metadata) if self.metadata else {},
            "clarification_needed": self.clarification_needed,
        }

