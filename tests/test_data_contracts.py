from __future__ import annotations

import sys
from pathlib import Path
from unittest import TestCase

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from nexa.connectors.base import DataConnector
from nexa.connectors.bigquery import BigQueryConnector
from nexa.connectors.ga4 import GA4Connector
from nexa.contracts.data_result import DataResult
from nexa.contracts.request_plan import RequestPlan


class DataContractTests(TestCase):
    def test_connectors_implement_data_connector(self) -> None:
        self.assertIsInstance(GA4Connector(), DataConnector)
        self.assertIsInstance(BigQueryConnector(), DataConnector)

    def test_ga4_output_matches_data_result_contract(self) -> None:
        plan = RequestPlan("ga4", "api_request", {"metrics": ["sessions"]}, "test")
        result = GA4Connector().execute(plan)

        self.assertIsInstance(result, DataResult)
        self.assertTrue(result.metadata.is_mock)
        self.assertFalse(result.metadata.contains_pii)
        self.assertEqual(result.metadata.aggregation_level, "aggregated")

    def test_bigquery_output_matches_data_result_contract(self) -> None:
        plan = RequestPlan("bigquery", "sql", "SELECT channel FROM synthetic", "test")
        result = BigQueryConnector().execute(plan)

        self.assertIsInstance(result, DataResult)
        self.assertTrue(result.metadata.is_mock)
        self.assertFalse(result.metadata.contains_pii)
        self.assertEqual(result.metadata.aggregation_level, "aggregated")

