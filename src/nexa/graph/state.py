from __future__ import annotations

from dataclasses import dataclass

from nexa.contracts.data_result import DataResult
from nexa.contracts.intent import IntentResult
from nexa.contracts.request_plan import RequestPlan
from nexa.contracts.response import AnalyticsResponse


@dataclass
class GraphState:
    question: str
    intent_result: IntentResult | None = None
    source: str | None = None
    request_plan: RequestPlan | None = None
    data_result: DataResult | None = None
    response: AnalyticsResponse | None = None

