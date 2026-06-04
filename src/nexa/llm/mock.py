from __future__ import annotations

from nexa.contracts.intent import IntentResult
from nexa.llm.base import LLMClient


class MockLLMClient(LLMClient):
    """Deterministic mock used while NesGen access is blocked."""

    def detect_intent(self, question: str) -> IntentResult:
        normalized = question.lower()

        if any(term in normalized for term in ("traffic", "sessions", "visits", "users by month")):
            return IntentResult(
                intent="traffic_analysis",
                confidence=0.88,
                rationale="The question asks for aggregated traffic trend metrics.",
            )

        if any(term in normalized for term in ("conversion", "conversions", "rate", "funnel")):
            return IntentResult(
                intent="conversion_analysis",
                confidence=0.86,
                rationale="The question asks for aggregated conversion performance.",
            )

        if any(term in normalized for term in ("sql", "warehouse", "bigquery", "custom query")):
            return IntentResult(
                intent="custom_sql_analysis",
                confidence=0.82,
                rationale="The question asks for a warehouse-style custom analysis.",
            )

        return IntentResult(
            intent="unknown",
            confidence=0.2,
            rationale="The mock intent detector could not classify the analytics request.",
        )
