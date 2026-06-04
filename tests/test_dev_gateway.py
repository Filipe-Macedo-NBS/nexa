from __future__ import annotations

import sys
from io import BytesIO
from pathlib import Path
from unittest import TestCase
from unittest.mock import MagicMock, patch
from urllib.error import HTTPError

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from nexa.config.settings import Settings
from nexa.connectors.dev_gateway import DevGatewayBigQueryConnector, DevGatewayGA4Connector
from nexa.contracts.request_plan import RequestPlan
from nexa.gateway.http import GatewayError, GatewayHttpClient
from nexa.llm.dev_gateway import DevGatewayLLMClient


class DevGatewayTests(TestCase):
    def test_gateway_llm_response_parses_intent_result(self) -> None:
        settings = _gateway_settings(dev_gateway_llm_payload_format="question")
        seen_payload = {}
        client = DevGatewayLLMClient(
            settings,
            post_json=lambda path, payload: _capture_payload(
                seen_payload,
                payload,
                {
                    "intent": "traffic_analysis",
                    "confidence": 0.91,
                    "rationale": "Gateway classified the question.",
                },
            ),
        )

        result = client.detect_intent("Show traffic")

        self.assertEqual(result.intent, "traffic_analysis")
        self.assertEqual(result.confidence, 0.91)
        self.assertEqual(seen_payload, {"question": "Show traffic"})

    def test_gateway_llm_can_send_messages_payload(self) -> None:
        settings = _gateway_settings(dev_gateway_llm_payload_format="messages")
        seen_payload = {}
        client = DevGatewayLLMClient(
            settings,
            post_json=lambda path, payload: _capture_payload(
                seen_payload,
                payload,
                {
                    "intent_result": {
                        "intent": "conversion_analysis",
                        "confidence": 0.88,
                        "rationale": "Gateway classified a chat-style request.",
                    }
                },
            ),
        )

        result = client.detect_intent("Show conversion rate")

        self.assertEqual(result.intent, "conversion_analysis")
        self.assertEqual(
            seen_payload,
            {"messages": [{"role": "user", "content": "Show conversion rate"}]},
        )

    def test_gateway_llm_can_send_chat_payload_with_model(self) -> None:
        settings = _gateway_settings(dev_gateway_llm_payload_format="chat", dev_gateway_llm_model="nexa-intent-dev")
        seen_payload = {}
        client = DevGatewayLLMClient(
            settings,
            post_json=lambda path, payload: _capture_payload(
                seen_payload,
                payload,
                {
                    "choices": [
                        {
                            "message": {
                                "content": (
                                    '{"intent":"traffic_analysis","confidence":0.9,'
                                    '"rationale":"The question asks for traffic metrics."}'
                                )
                            }
                        }
                    ]
                },
            ),
        )

        result = client.detect_intent("Show traffic by month")

        self.assertEqual(result.intent, "traffic_analysis")
        self.assertEqual(result.confidence, 0.9)
        self.assertEqual(seen_payload["model"], "nexa-intent-dev")
        self.assertEqual(seen_payload["messages"][0]["role"], "system")
        self.assertIn("Return only JSON", seen_payload["messages"][0]["content"])
        self.assertEqual(seen_payload["messages"][1]["role"], "user")
        self.assertIn("traffic_analysis", seen_payload["messages"][1]["content"])
        self.assertIn("Show traffic by month", seen_payload["messages"][1]["content"])

    def test_gateway_llm_invalid_chat_json_falls_back_to_unknown(self) -> None:
        settings = _gateway_settings(dev_gateway_llm_payload_format="chat")
        client = DevGatewayLLMClient(
            settings,
            post_json=lambda path, payload: {
                "choices": [{"message": {"content": "not json"}}],
            },
        )

        result = client.detect_intent("Show traffic")

        self.assertEqual(result.intent, "unknown")
        self.assertEqual(result.confidence, 0.0)
        self.assertEqual(result.rationale, "The model did not return a valid structured classification.")

    def test_gateway_ga4_response_parses_data_result(self) -> None:
        connector = DevGatewayGA4Connector(
            _gateway_settings(),
            post_json=lambda path, payload: {
                "rows": [{"month": "2026-01", "sessions": 10}],
                "metadata": {"is_mock": True, "contains_pii": False, "aggregation_level": "aggregated"},
                "trace_id": "trace-123",
            },
        )
        plan = RequestPlan("ga4", "api_request", {"metrics": ["sessions"]}, "test")

        result = connector.execute(plan)

        self.assertEqual(result.source, "ga4")
        self.assertFalse(result.metadata.contains_pii)
        self.assertEqual(result.metadata.aggregation_level, "aggregated")
        self.assertEqual(result.metadata.trace_id, "trace-123")

    def test_gateway_bigquery_rejects_pii_response(self) -> None:
        connector = DevGatewayBigQueryConnector(
            _gateway_settings(),
            post_json=lambda path, payload: {
                "rows": [{"email": "person@example.com"}],
                "metadata": {"contains_pii": True, "aggregation_level": "row"},
            },
        )
        plan = RequestPlan("bigquery", "sql", "SELECT COUNT(*) FROM table", "test")

        with self.assertRaises(GatewayError):
            connector.execute(plan)

    def test_gateway_http_error_is_controlled(self) -> None:
        client = GatewayHttpClient("https://gateway.test", "secret")

        with patch("nexa.gateway.http.request.urlopen", side_effect=_raise_http_error):
            with self.assertRaises(GatewayError):
                client.post_json("/ga4/report", {"hello": "world"})


def _gateway_settings(
    dev_gateway_llm_payload_format: str = "chat",
    dev_gateway_llm_model: str | None = None,
) -> Settings:
    return Settings(
        runtime_mode="dev",
        llm_provider="dev_gateway",
        data_provider="dev_gateway",
        enable_dev_mode=True,
        dev_gateway_base_url="https://gateway.test",
        dev_gateway_api_key="secret",
        dev_gateway_llm_payload_format=dev_gateway_llm_payload_format,
        dev_gateway_llm_model=dev_gateway_llm_model,
    )


def _capture_payload(
    seen_payload: dict[str, object],
    payload: object,
    response: dict[str, object],
) -> dict[str, object]:
    seen_payload.update(payload)  # type: ignore[arg-type]
    return response


def _raise_http_error(*args: object, **kwargs: object) -> None:
    response = MagicMock()
    response.headers = {}
    error = HTTPError("https://gateway.test/ga4/report", 401, "Unauthorized", response.headers, BytesIO())
    try:
        raise error
    finally:
        error.close()
