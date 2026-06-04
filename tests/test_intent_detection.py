from __future__ import annotations

import sys
from pathlib import Path
from unittest import TestCase

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from nexa.contracts.intent import IntentResult
from nexa.graph.nodes.intent_detection import detect_intent
from nexa.llm.mock import MockLLMClient


class IntentDetectionTests(TestCase):
    def test_intent_detection_returns_structured_result(self) -> None:
        result = detect_intent("Show traffic by month", MockLLMClient())

        self.assertIsInstance(result, IntentResult)
        self.assertEqual(result.intent, "traffic_analysis")
        self.assertGreaterEqual(result.confidence, 0.6)
        self.assertTrue(result.rationale)
