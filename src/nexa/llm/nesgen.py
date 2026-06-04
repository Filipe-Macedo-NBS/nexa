from __future__ import annotations

from nexa.contracts.intent import IntentResult
from nexa.llm.base import LLMClient


class NesGenLLMClient(LLMClient):
    """Future enterprise adapter. Not wired while NesGen access is blocked."""

    def detect_intent(self, question: str) -> IntentResult:
        raise NotImplementedError("NesGen integration is out of scope for this scaffold.")

