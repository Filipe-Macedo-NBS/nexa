from __future__ import annotations

from nexa.contracts.intent import IntentResult
from nexa.llm.base import LLMClient


class DevLLMClient(LLMClient):
    """Local-only adapter placeholder gated by explicit dev configuration."""

    def detect_intent(self, question: str) -> IntentResult:
        raise NotImplementedError("DevLLMClient is not implemented in the initial scaffold.")

