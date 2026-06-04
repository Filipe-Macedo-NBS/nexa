from __future__ import annotations

from nexa.contracts.intent import IntentResult
from nexa.llm.base import LLMClient


def detect_intent(question: str, llm_client: LLMClient) -> IntentResult:
    return llm_client.detect_intent(question)

