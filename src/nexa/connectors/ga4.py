from __future__ import annotations

from nexa.connectors.base import DataConnector
from nexa.contracts.data_result import DataResult, DataResultMetadata
from nexa.contracts.request_plan import RequestPlan


class GA4Connector(DataConnector):
    source = "ga4"

    def execute(self, plan: RequestPlan) -> DataResult:
        if plan.source != self.source:
            raise ValueError(f"GA4Connector cannot execute source: {plan.source}")

        rows = [
            {"month": "2026-01", "sessions": 12000, "conversions": 420},
            {"month": "2026-02", "sessions": 13500, "conversions": 480},
            {"month": "2026-03", "sessions": 14200, "conversions": 515},
        ]
        return DataResult(
            source=self.source,
            request=plan.query_or_payload,
            rows=rows,
            metadata=DataResultMetadata(
                is_mock=True,
                contains_pii=False,
                aggregation_level="aggregated",
            ),
        )

