from __future__ import annotations

from abc import ABC, abstractmethod

from nexa.contracts.intent import IntentResult


class LLMClient(ABC):
    @abstractmethod
    def detect_intent(self, question: str) -> IntentResult:
        """Return a structured intent result for an analytics question."""

