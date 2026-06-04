from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Mapping

from nexa.config.settings import Settings
from nexa.connectors.base import DataConnector
from nexa.contracts.data_result import DataResult, DataResultMetadata
from nexa.contracts.request_plan import RequestPlan
from nexa.gateway.http import GatewayError, GatewayHttpClient


GatewayPost = Callable[[str, Mapping[str, Any]], dict[str, Any]]


@dataclass(frozen=True)
class DevGatewayGA4Connector(DataConnector):
    settings: Settings
    post_json: GatewayPost | None = None

    source = "ga4"

    def execute(self, plan: RequestPlan) -> DataResult:
        if plan.source != self.source:
            raise ValueError(f"DevGatewayGA4Connector cannot execute source: {plan.source}")
        response = self._post(self.settings.dev_gateway_ga4_path, {"plan": _plan_to_payload(plan)})
        return _data_result_from_gateway(self.source, plan, response)

    def _post(self, path: str, payload: Mapping[str, Any]) -> dict[str, Any]:
        if self.post_json:
            return self.post_json(path, payload)
        return GatewayHttpClient.from_settings(self.settings).post_json(path, payload)


@dataclass(frozen=True)
class DevGatewayBigQueryConnector(DataConnector):
    settings: Settings
    post_json: GatewayPost | None = None

    source = "bigquery"

    def execute(self, plan: RequestPlan) -> DataResult:
        if plan.source != self.source:
            raise ValueError(f"DevGatewayBigQueryConnector cannot execute source: {plan.source}")
        response = self._post(self.settings.dev_gateway_bigquery_path, {"plan": _plan_to_payload(plan)})
        return _data_result_from_gateway(self.source, plan, response)

    def _post(self, path: str, payload: Mapping[str, Any]) -> dict[str, Any]:
        if self.post_json:
            return self.post_json(path, payload)
        return GatewayHttpClient.from_settings(self.settings).post_json(path, payload)


def _plan_to_payload(plan: RequestPlan) -> dict[str, Any]:
    return {
        "source": plan.source,
        "request_type": plan.request_type,
        "query_or_payload": plan.query_or_payload,
        "explanation": plan.explanation,
    }


def _data_result_from_gateway(source: str, plan: RequestPlan, response: Mapping[str, Any]) -> DataResult:
    rows = response.get("rows")
    if not isinstance(rows, list):
        raise GatewayError("Gateway data response must include a rows list.")

    metadata = response.get("metadata")
    if not isinstance(metadata, Mapping):
        metadata = {}

    contains_pii = bool(metadata.get("contains_pii", False))
    aggregation_level = str(metadata.get("aggregation_level", "aggregated"))
    if contains_pii:
        raise GatewayError("Gateway data response was rejected because it is marked as containing PII.")
    if aggregation_level != "aggregated":
        raise GatewayError("Gateway data response must be aggregated.")

    trace_id = response.get("trace_id") or metadata.get("trace_id")
    return DataResult(
        source=source,
        request=plan.query_or_payload,
        rows=[dict(row) for row in rows],
        metadata=DataResultMetadata(
            is_mock=bool(metadata.get("is_mock", False)),
            contains_pii=False,
            aggregation_level="aggregated",
            trace_id=str(trace_id) if trace_id else None,
        ),
    )
