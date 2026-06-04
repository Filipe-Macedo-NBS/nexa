from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from nexa.config.settings import Settings
from nexa.connectors.base import DataConnector
from nexa.contracts.data_result import DataResult, DataResultMetadata
from nexa.contracts.request_plan import RequestPlan


DISALLOWED_GA4_FIELDS = {
    "clientId",
    "fullUserId",
    "hostName",
    "signedInWithUserId",
    "userId",
    "userPseudoId",
}


@dataclass(frozen=True)
class GoogleGA4Connector(DataConnector):
    settings: Settings

    source = "ga4"

    def execute(self, plan: RequestPlan) -> DataResult:
        if plan.source != self.source:
            raise ValueError(f"GoogleGA4Connector cannot execute source: {plan.source}")
        if not isinstance(plan.query_or_payload, dict):
            raise ValueError("GoogleGA4Connector requires an API request payload plan.")
        if not self.settings.ga4_property_id:
            raise ValueError("GoogleGA4Connector requires NEXA_GA4_PROPERTY_ID.")

        dimensions = [str(value) for value in plan.query_or_payload.get("dimensions", [])]
        metrics = [str(value) for value in plan.query_or_payload.get("metrics", [])]
        self._validate_fields(dimensions + metrics)

        try:
            from google.analytics.data_v1beta import BetaAnalyticsDataClient
            from google.analytics.data_v1beta.types import DateRange, Dimension, Metric, RunReportRequest
        except ImportError as exc:
            raise RuntimeError(
                "Google GA4 dev connector requires the google-dev optional dependencies."
            ) from exc

        request = RunReportRequest(
            property=f"properties/{self.settings.ga4_property_id}",
            dimensions=[Dimension(name=name) for name in dimensions],
            metrics=[Metric(name=name) for name in metrics],
            date_ranges=[DateRange(start_date="90daysAgo", end_date="today")],
        )
        response = BetaAnalyticsDataClient().run_report(request)
        return DataResult(
            source=self.source,
            request=plan.query_or_payload,
            rows=_ga4_rows_to_dicts(dimensions, metrics, response.rows),
            metadata=DataResultMetadata(
                is_mock=False,
                contains_pii=False,
                aggregation_level="aggregated",
            ),
        )

    def _validate_fields(self, fields: list[str]) -> None:
        disallowed = {field.lower() for field in DISALLOWED_GA4_FIELDS}
        for field in fields:
            if field.lower() in disallowed:
                raise ValueError(f"GA4 dev request references disallowed person-level field: {field}")


def _ga4_rows_to_dicts(dimensions: list[str], metrics: list[str], rows: list[Any]) -> list[dict[str, Any]]:
    parsed_rows: list[dict[str, Any]] = []
    for row in rows:
        parsed: dict[str, Any] = {}
        for index, name in enumerate(dimensions):
            parsed[name] = row.dimension_values[index].value
        for index, name in enumerate(metrics):
            raw_value = row.metric_values[index].value
            parsed[name] = _parse_metric(raw_value)
        parsed_rows.append(parsed)
    return parsed_rows


def _parse_metric(value: str) -> int | float | str:
    try:
        number = float(value)
    except ValueError:
        return value
    if number.is_integer():
        return int(number)
    return number
