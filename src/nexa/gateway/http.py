from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any, Mapping
from urllib import error, request
from urllib.parse import urljoin

from nexa.config.settings import Settings


class GatewayError(RuntimeError):
    """Controlled failure for dev gateway HTTP issues."""


@dataclass(frozen=True)
class GatewayHttpClient:
    base_url: str
    api_key: str
    api_key_header: str = "Authorization"
    timeout_seconds: float = 10.0

    @classmethod
    def from_settings(cls, settings: Settings) -> "GatewayHttpClient":
        if not settings.dev_gateway_base_url or not settings.dev_gateway_api_key:
            raise GatewayError("Dev gateway base URL and API key are required.")
        return cls(
            base_url=settings.dev_gateway_base_url,
            api_key=settings.dev_gateway_api_key,
            api_key_header=settings.dev_gateway_api_key_header,
        )

    def post_json(self, path: str, payload: Mapping[str, Any]) -> dict[str, Any]:
        url = urljoin(self.base_url.rstrip("/") + "/", path.lstrip("/"))
        body = json.dumps(dict(payload)).encode("utf-8")
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json",
            self.api_key_header: self._header_value(),
        }
        req = request.Request(url, data=body, headers=headers, method="POST")

        try:
            with request.urlopen(req, timeout=self.timeout_seconds) as response:
                raw = response.read().decode("utf-8")
        except error.HTTPError as exc:
            raise GatewayError(f"Dev gateway returned HTTP {exc.code}.") from exc
        except error.URLError as exc:
            raise GatewayError(f"Dev gateway request failed: {exc.reason}.") from exc
        except TimeoutError as exc:
            raise GatewayError("Dev gateway request timed out.") from exc

        try:
            decoded = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise GatewayError("Dev gateway returned malformed JSON.") from exc
        if not isinstance(decoded, dict):
            raise GatewayError("Dev gateway response must be a JSON object.")
        return decoded

    def _header_value(self) -> str:
        if self.api_key_header.lower() == "authorization":
            return f"Bearer {self.api_key}"
        return self.api_key
