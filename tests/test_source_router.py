from __future__ import annotations

import inspect
import sys
from pathlib import Path
from unittest import TestCase

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from nexa.contracts.intent import IntentResult
from nexa.graph.nodes.source_router import route_source


class SourceRouterTests(TestCase):
    def test_source_router_consumes_intent_result(self) -> None:
        source = route_source(IntentResult("custom_sql_analysis", 0.91, "Warehouse analysis."))

        self.assertEqual(source, "bigquery")

    def test_source_router_does_not_accept_raw_question(self) -> None:
        parameters = inspect.signature(route_source).parameters

        self.assertEqual(list(parameters), ["intent_result"])

    def test_low_confidence_does_not_force_route(self) -> None:
        source = route_source(IntentResult("traffic_analysis", 0.4, "Too uncertain."))

        self.assertIsNone(source)

