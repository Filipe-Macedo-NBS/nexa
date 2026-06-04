from __future__ import annotations

import sys
from pathlib import Path
from unittest import TestCase

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from nexa.config.settings import Settings
from nexa.connectors.google_bigquery import GoogleBigQueryConnector
from nexa.connectors.google_ga4 import GoogleGA4Connector
from nexa.contracts.request_plan import RequestPlan


class GoogleDevConnectorTests(TestCase):
    def test_ga4_rejects_person_level_field(self) -> None:
        connector = GoogleGA4Connector(_google_settings())
        plan = RequestPlan("ga4", "api_request", {"dimensions": ["userId"], "metrics": ["sessions"]}, "test")

        with self.assertRaises(ValueError):
            connector.execute(plan)

    def test_bigquery_rejects_person_level_field(self) -> None:
        connector = GoogleBigQueryConnector(_google_settings())
        plan = RequestPlan("bigquery", "sql", "SELECT user_id FROM dev.analytics.events", "test")

        with self.assertRaises(ValueError):
            connector.execute(plan)

    def test_bigquery_qualifies_synthetic_table_to_allowed_dataset(self) -> None:
        connector = GoogleBigQueryConnector(_google_settings())

        query = connector._qualify_and_validate_query("SELECT channel FROM synthetic_channel_performance")

        self.assertIn("dev-project.nexa_dev_analytics.synthetic_channel_performance", query)


def _google_settings() -> Settings:
    return Settings(
        runtime_mode="dev",
        llm_provider="mock",
        data_provider="google_dev",
        enable_dev_mode=True,
        google_application_credentials="C:\\secure\\nexa-dev-sa.json",
        ga4_property_id="123456789",
        gcp_project_id="dev-project",
        bq_allowed_dataset="nexa_dev_analytics",
        bq_location="EU",
    )
