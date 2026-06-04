from __future__ import annotations

import sys
from pathlib import Path
from unittest import TestCase

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from nexa.config.settings import PUBLIC_LLM_PROVIDERS, load_settings
from nexa.llm.nesgen import NesGenLLMClient


class NoPublicLLMTests(TestCase):
    def test_public_llm_providers_are_rejected(self) -> None:
        for provider in PUBLIC_LLM_PROVIDERS:
            with self.subTest(provider=provider):
                with self.assertRaises(ValueError):
                    load_settings({"NEXA_RUNTIME_MODE": "mock", "LLM_PROVIDER": provider, "DATA_PROVIDER": "mock"})

    def test_nesgen_client_is_placeholder_only(self) -> None:
        with self.assertRaises(NotImplementedError):
            NesGenLLMClient().detect_intent("Show traffic")

