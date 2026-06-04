from __future__ import annotations

import sys
from pathlib import Path
from unittest import TestCase

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from nexa.config.settings import load_settings
from nexa.graph.graph import build_default_graph
from nexa.mcp.tools import ANALYTICS_TOOLS, ask_data


class AskDataFlowTests(TestCase):
    def test_ask_data_runs_end_to_end_with_mock_data(self) -> None:
        response = ask_data("Show me traffic by month for Purina UK", graph=_mock_graph())

        self.assertEqual(response["source"], "ga4")
        self.assertEqual(response["ui_app"], "chart")
        self.assertGreater(len(response["data"]), 0)
        self.assertTrue(response["metadata"]["is_mock"])
        self.assertFalse(response["metadata"]["contains_pii"])
        self.assertEqual(response["metadata"]["aggregation_level"], "aggregated")

    def test_only_one_analytics_tool_is_exposed(self) -> None:
        self.assertEqual(list(ANALYTICS_TOOLS), ["ask_data"])

    def test_unknown_question_returns_clarification(self) -> None:
        response = ask_data("Can you summarize this project meeting agenda?", graph=_mock_graph())

        self.assertIsNone(response["source"])
        self.assertTrue(response["clarification_needed"])


def _mock_graph():
    return build_default_graph(load_settings({}))
