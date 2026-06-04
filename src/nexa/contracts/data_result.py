from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True)
class DataResultMetadata:
    is_mock: bool
    contains_pii: bool
    aggregation_level: str
    trace_id: str | None = None


@dataclass(frozen=True)
class DataResult:
    source: str
    request: dict[str, Any] | str
    rows: list[dict[str, Any]]
    metadata: DataResultMetadata

    def to_dict(self) -> dict[str, Any]:
        return {
            "source": self.source,
            "request": self.request,
            "rows": self.rows,
            "metadata": asdict(self.metadata),
        }
