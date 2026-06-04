from __future__ import annotations

from nexa.contracts.intent import IntentResult


INTENT_TO_SOURCE = {
    "traffic_analysis": "ga4",
    "conversion_analysis": "ga4",
    "custom_sql_analysis": "bigquery",
}


def route_source(intent_result: IntentResult) -> str | None:
    if not intent_result.is_actionable:
        return None
    return INTENT_TO_SOURCE.get(intent_result.intent)

