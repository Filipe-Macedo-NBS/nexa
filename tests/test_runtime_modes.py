from __future__ import annotations

import os
import shutil
import sys
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from nexa.config.settings import Settings, load_settings
from nexa.graph.graph import NexaGraph, build_default_graph
from nexa.llm.mock import MockLLMClient


class RuntimeModeTests(TestCase):
    def test_mock_is_default_runtime(self) -> None:
        settings = load_settings({})

        self.assertEqual(settings.runtime_mode, "mock")
        self.assertEqual(settings.llm_provider, "mock")
        self.assertEqual(settings.data_provider, "mock")

    def test_mock_llm_client_is_default(self) -> None:
        graph = build_default_graph(load_settings({}))

        self.assertIsInstance(graph.llm_client, MockLLMClient)

    def test_dev_mode_requires_explicit_flag(self) -> None:
        with self.assertRaises(ValueError):
            load_settings({"NEXA_RUNTIME_MODE": "dev", "LLM_PROVIDER": "dev"})

    def test_dev_gateway_requires_base_url_and_api_key(self) -> None:
        with self.assertRaises(ValueError):
            load_settings(
                {
                    "NEXA_RUNTIME_MODE": "dev",
                    "NEXA_ENABLE_DEV_MODE": "true",
                    "LLM_PROVIDER": "dev_gateway",
                    "DATA_PROVIDER": "dev_gateway",
                }
            )

    def test_dev_gateway_is_allowed_with_explicit_configuration(self) -> None:
        settings = load_settings(
            {
                "NEXA_RUNTIME_MODE": "dev",
                "NEXA_ENABLE_DEV_MODE": "true",
                "LLM_PROVIDER": "dev_gateway",
                "DATA_PROVIDER": "dev_gateway",
                "NEXA_DEV_GATEWAY_BASE_URL": "https://gateway.test",
                "NEXA_DEV_GATEWAY_API_KEY": "secret",
            }
        )

        self.assertEqual(settings.llm_provider, "dev_gateway")
        self.assertEqual(settings.data_provider, "dev_gateway")
        self.assertEqual(settings.dev_gateway_llm_path, "/chat/completions")
        self.assertEqual(settings.dev_gateway_llm_payload_format, "chat")

    def test_google_dev_requires_google_settings(self) -> None:
        with self.assertRaises(ValueError):
            load_settings(
                {
                    "NEXA_RUNTIME_MODE": "dev",
                    "NEXA_ENABLE_DEV_MODE": "true",
                    "LLM_PROVIDER": "mock",
                    "DATA_PROVIDER": "google_dev",
                }
            )

    def test_load_settings_reads_local_dotenv_when_env_not_provided(self) -> None:
        temp_dir = ROOT / ".test-tmp" / "dotenv-read"
        _reset_temp_dir(temp_dir)
        try:
            env_file = temp_dir / ".env"
            env_file.write_text(
                "\n".join(
                    [
                        "NEXA_RUNTIME_MODE=dev",
                        "NEXA_ENABLE_DEV_MODE=true",
                        "LLM_PROVIDER=dev_gateway",
                        "DATA_PROVIDER=mock",
                        "NEXA_DEV_GATEWAY_BASE_URL=https://gateway.test",
                        "NEXA_DEV_GATEWAY_API_KEY=secret",
                        "NEXA_DEV_GATEWAY_LLM_PAYLOAD_FORMAT=chat",
                        "NEXA_DEV_GATEWAY_LLM_MODEL=nexa-intent-dev",
                    ]
                ),
                encoding="utf-8",
            )

            with patch("nexa.config.settings.Path.cwd", return_value=temp_dir):
                with patch.dict(os.environ, {}, clear=True):
                    settings = load_settings()
        finally:
            shutil.rmtree(temp_dir, ignore_errors=True)

        self.assertEqual(settings.runtime_mode, "dev")
        self.assertEqual(settings.llm_provider, "dev_gateway")
        self.assertEqual(settings.data_provider, "mock")
        self.assertEqual(settings.dev_gateway_llm_payload_format, "chat")
        self.assertEqual(settings.dev_gateway_llm_model, "nexa-intent-dev")

    def test_real_environment_overrides_local_dotenv(self) -> None:
        temp_dir = ROOT / ".test-tmp" / "dotenv-override"
        _reset_temp_dir(temp_dir)
        try:
            env_file = temp_dir / ".env"
            env_file.write_text("NEXA_RUNTIME_MODE=dev\nLLM_PROVIDER=dev_gateway", encoding="utf-8")

            with patch("nexa.config.settings.Path.cwd", return_value=temp_dir):
                with patch.dict(
                    os.environ,
                    {
                        "NEXA_RUNTIME_MODE": "mock",
                        "LLM_PROVIDER": "mock",
                        "DATA_PROVIDER": "mock",
                    },
                    clear=True,
                ):
                    settings = load_settings()
        finally:
            shutil.rmtree(temp_dir, ignore_errors=True)

        self.assertEqual(settings.runtime_mode, "mock")
        self.assertEqual(settings.llm_provider, "mock")

    def test_enterprise_mode_is_declared_not_executable(self) -> None:
        with self.assertRaises(NotImplementedError):
            load_settings({"NEXA_RUNTIME_MODE": "enterprise", "LLM_PROVIDER": "nesgen", "DATA_PROVIDER": "mulesoft"})

    def test_future_nesgen_adoption_does_not_change_graph_type(self) -> None:
        graph = build_default_graph(load_settings({}))

        self.assertIsInstance(graph, NexaGraph)
        self.assertEqual(
            graph.node_order,
            ("intent_detection", "source_router", "request_planner", "executor", "responder"),
        )


def _reset_temp_dir(path: Path) -> None:
    shutil.rmtree(path, ignore_errors=True)
    path.mkdir(parents=True)
