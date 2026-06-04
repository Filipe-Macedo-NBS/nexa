from __future__ import annotations

from nexa.contracts.intent import IntentResult
from nexa.contracts.request_plan import RequestPlan


def plan_request(question: str, intent_result: IntentResult, source: str) -> RequestPlan:
    if source == "ga4":
        return RequestPlan(
            source="ga4",
            request_type="api_request",
            query_or_payload={
                "dimensions": ["month"],
                "metrics": ["sessions", "conversions"],
                "filters": {"question": question, "intent": intent_result.intent},
            },
            explanation="Build an aggregated GA4 API-style request for the detected intent.",
        )

    if source == "bigquery":
        return RequestPlan(
            source="bigquery",
            request_type="sql",
            query_or_payload=(
                "SELECT channel, SUM(sessions) AS sessions, "
                "AVG(conversion_rate) AS conversion_rate "
                "FROM synthetic_channel_performance "
                "GROUP BY channel"
            ),
            explanation="Build a synthetic aggregate SQL plan for BigQuery.",
        )

    raise ValueError(f"Unsupported source: {source}")

