from __future__ import annotations

from nexa.contracts.response import AnalyticsResponse
from nexa.graph.state import GraphState


def build_response(state: GraphState) -> AnalyticsResponse:
    if state.intent_result is None or not state.intent_result.is_actionable:
        return AnalyticsResponse(
            answer=(
                "I could not confidently identify the analytics intent. "
                "Please ask for traffic, conversion, or custom SQL-style analysis."
            ),
            source=None,
            ui_app="table",
            clarification_needed=True,
        )

    if state.data_result is None:
        raise ValueError("Cannot build a data response without a data result.")

    ui_app = "chart" if state.intent_result.intent in {"traffic_analysis", "conversion_analysis"} else "table"
    source_label = "GA4" if state.data_result.source == "ga4" else "BigQuery"
    return AnalyticsResponse(
        answer=f"Here is a mock {state.intent_result.intent.replace('_', ' ')} result from {source_label}.",
        source=state.data_result.source,
        ui_app=ui_app,
        data=state.data_result.rows,
        metadata=state.data_result.metadata,
    )

