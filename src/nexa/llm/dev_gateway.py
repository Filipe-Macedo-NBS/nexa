from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any, Callable, Mapping

from nexa.config.settings import Settings
from nexa.contracts.intent import IntentResult
from nexa.gateway.http import GatewayHttpClient
from nexa.llm.base import LLMClient


GatewayPost = Callable[[str, Mapping[str, Any]], dict[str, Any]]

ALLOWED_INTENTS = {"traffic_analysis", "conversion_analysis", "custom_sql_analysis", "unknown"}
INVALID_MODEL_OUTPUT = IntentResult(
    intent="unknown",
    confidence=0.0,
    rationale="The model did not return a valid structured classification.",
)
INTENT_SYSTEM_PROMPT = """You classify analytics questions for Nexa.
Return only JSON. Do not answer the user question. Do not include Markdown.
Do not invent intents. If no intent fits, use unknown. Do not provide chain-of-thought.
Use rationale, not reasoning. Keep rationale short and non-sensitive."""


@dataclass(frozen=True)
class DevGatewayLLMClient(LLMClient):
    """Dev-only URL/API-key adapter that mimics NesGen-style intent detection."""

    settings: Settings
    post_json: GatewayPost | None = None

    def detect_intent(self, question: str) -> IntentResult:
        response = self._post(self.settings.dev_gateway_llm_path, self._payload_for(question))
        return self._intent_from_response(response)

    def _intent_from_response(self, response: Mapping[str, Any]) -> IntentResult:
        result = self._extract_intent_payload(response)
        if not isinstance(result, Mapping):
            return INVALID_MODEL_OUTPUT

        try:
            intent_result = IntentResult(
                intent=str(result["intent"]),
                confidence=float(result["confidence"]),
                rationale=str(result.get("rationale", "Gateway returned a structured intent result.")),
            )
        except (KeyError, TypeError, ValueError):
            return INVALID_MODEL_OUTPUT

        if not self._is_valid_intent_result(intent_result):
            return INVALID_MODEL_OUTPUT
        return intent_result

    def _extract_intent_payload(self, response: Mapping[str, Any]) -> Mapping[str, Any] | None:
        if "choices" in response:
            return self._extract_chat_completion_payload(response)
        result = response.get("intent_result", response)
        return result if isinstance(result, Mapping) else None

    def _extract_chat_completion_payload(self, response: Mapping[str, Any]) -> Mapping[str, Any] | None:
        choices = response.get("choices")
        if not isinstance(choices, list) or not choices:
            return None
        first_choice = choices[0]
        if not isinstance(first_choice, Mapping):
            return None
        message = first_choice.get("message")
        if not isinstance(message, Mapping):
            return None
        content = message.get("content")
        if isinstance(content, Mapping):
            parsed = content
        elif isinstance(content, str):
            try:
                parsed = json.loads(content)
            except json.JSONDecodeError:
                return None
        else:
            return None

        result = parsed.get("intent_result", parsed)
        return result if isinstance(result, Mapping) else None

    def _is_valid_intent_result(self, result: IntentResult) -> bool:
        rationale = result.rationale.strip()
        return (
            result.intent in ALLOWED_INTENTS
            and 0.0 <= result.confidence <= 1.0
            and bool(rationale)
            and len(rationale) <= 300
        )

    def _post(self, path: str, payload: Mapping[str, Any]) -> dict[str, Any]:
        if self.post_json:
            return self.post_json(path, payload)
        return GatewayHttpClient.from_settings(self.settings).post_json(path, payload)

    def _payload_for(self, question: str) -> dict[str, Any]:
        if self.settings.dev_gateway_llm_payload_format == "chat":
            payload: dict[str, Any] = {
                "messages": [
                    {"role": "system", "content": INTENT_SYSTEM_PROMPT},
                    {"role": "user", "content": self._user_prompt_for(question)},
                ]
            }
            if self.settings.dev_gateway_llm_model:
                payload["model"] = self.settings.dev_gateway_llm_model
            return payload

        if self.settings.dev_gateway_llm_payload_format == "messages":
            return {
                "messages": [
                    {
                        "role": "user",
                        "content": question,
                    }
                ]
            }
        return {"question": question}

    def _user_prompt_for(self, question: str) -> str:
        return (
            "Classify this analytics question into one of these intents: "
            "traffic_analysis, conversion_analysis, custom_sql_analysis, unknown.\n"
            "Return JSON with exactly these fields: intent, confidence, rationale.\n"
            f"Question: {question}"
        )
