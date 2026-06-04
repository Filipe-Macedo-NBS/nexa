from __future__ import annotations

from nexa.connectors.base import DataConnector
from nexa.contracts.data_result import DataResult, DataResultMetadata
from nexa.contracts.request_plan import RequestPlan


class BigQueryConnector(DataConnector):
    source = "bigquery"

    def execute(self, plan: RequestPlan) -> DataResult:
        if plan.source != self.source:
            raise ValueError(f"BigQueryConnector cannot execute source: {plan.source}")

        rows = [
            {"channel": "organic_search", "sessions": 22000, "conversion_rate": 0.036},
            {"channel": "paid_search", "sessions": 9400, "conversion_rate": 0.041},
            {"channel": "email", "sessions": 5100, "conversion_rate": 0.052},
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

