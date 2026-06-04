from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class RequestPlan:
    source: str
    request_type: str
    query_or_payload: dict[str, Any] | str
    explanation: str

