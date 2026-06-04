from __future__ import annotations

from nexa.connectors.base import DataConnector
from nexa.contracts.data_result import DataResult
from nexa.contracts.request_plan import RequestPlan


def execute_request(plan: RequestPlan, connectors: dict[str, DataConnector]) -> DataResult:
    connector = connectors.get(plan.source)
    if connector is None:
        raise ValueError(f"No connector registered for source: {plan.source}")
    return connector.execute(plan)

