from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class IntentResult:
    intent: str
    confidence: float
    rationale: str

    @property
    def is_actionable(self) -> bool:
        return self.intent != "unknown" and self.confidence >= 0.6
