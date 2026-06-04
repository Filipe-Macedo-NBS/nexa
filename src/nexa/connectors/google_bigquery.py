from __future__ import annotations

import re
from dataclasses import dataclass

from nexa.config.settings import Settings
from nexa.connectors.base import DataConnector
from nexa.contracts.data_result import DataResult, DataResultMetadata
from nexa.contracts.request_plan import RequestPlan


DISALLOWED_BIGQUERY_TERMS = {
    "client_id",
    "email",
    "full_name",
    "phone",
    "user_id",
    "userid",
}


@dataclass(frozen=True)
class GoogleBigQueryConnector(DataConnector):
    settings: Settings

    source = "bigquery"

    def execute(self, plan: RequestPlan) -> DataResult:
        if plan.source != self.source:
            raise ValueError(f"GoogleBigQueryConnector cannot execute source: {plan.source}")
        if not isinstance(plan.query_or_payload, str):
            raise ValueError("GoogleBigQueryConnector requires a SQL string plan.")

        query = self._qualify_and_validate_query(plan.query_or_payload)
        try:
            from google.cloud import bigquery
        except ImportError as exc:
            raise RuntimeError(
                "Google BigQuery dev connector requires the google-dev optional dependencies."
            ) from exc

        client = bigquery.Client(project=self.settings.gcp_project_id, location=self.settings.bq_location)
        job_config = bigquery.QueryJobConfig(maximum_bytes_billed=100_000_000)
        rows = [dict(row.items()) for row in client.query(query, job_config=job_config).result()]
        return DataResult(
            source=self.source,
            request=query,
            rows=rows,
            metadata=DataResultMetadata(
                is_mock=False,
                contains_pii=False,
                aggregation_level="aggregated",
            ),
        )

    def _qualify_and_validate_query(self, query: str) -> str:
        normalized = query.lower()
        for term in DISALLOWED_BIGQUERY_TERMS:
            if re.search(rf"\b{re.escape(term)}\b", normalized):
                raise ValueError(f"BigQuery dev query references disallowed person-level field: {term}")

        if not self.settings.gcp_project_id or not self.settings.bq_allowed_dataset:
            raise ValueError("Google BigQuery dev connector requires project and allowed dataset settings.")

        allowed_prefix = f"{self.settings.gcp_project_id}.{self.settings.bq_allowed_dataset}".lower()
        if "synthetic_channel_performance" in normalized and allowed_prefix not in normalized:
            table = f"`{self.settings.gcp_project_id}.{self.settings.bq_allowed_dataset}.synthetic_channel_performance`"
            query = re.sub(r"\bsynthetic_channel_performance\b", table, query, flags=re.IGNORECASE)
            normalized = query.lower()

        if allowed_prefix not in normalized:
            raise ValueError("BigQuery dev query must reference the configured allowed dataset.")
        return query
