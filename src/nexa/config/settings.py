from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Mapping


PUBLIC_LLM_PROVIDERS = {
    "anthropic",
    "azure_openai",
    "claude",
    "gemini",
    "google",
    "gpt",
    "openai",
}


@dataclass(frozen=True)
class Settings:
    runtime_mode: str = "mock"
    llm_provider: str = "mock"
    data_provider: str = "mock"
    enable_dev_mode: bool = False
    dev_gateway_base_url: str | None = None
    dev_gateway_api_key: str | None = None
    dev_gateway_api_key_header: str = "Authorization"
    dev_gateway_llm_path: str = "/chat/completions"
    dev_gateway_llm_payload_format: str = "chat"
    dev_gateway_llm_model: str | None = None
    dev_gateway_ga4_path: str = "/ga4/report"
    dev_gateway_bigquery_path: str = "/bigquery/query"
    google_application_credentials: str | None = None
    ga4_property_id: str | None = None
    gcp_project_id: str | None = None
    bq_allowed_dataset: str | None = None
    bq_location: str | None = None

    def validate(self) -> None:
        if self.llm_provider in PUBLIC_LLM_PROVIDERS:
            raise ValueError("Public LLM providers are not allowed in Nexa.")

        if self.runtime_mode == "mock":
            if self.llm_provider != "mock":
                raise ValueError("Mock mode must use MockLLMClient.")
            if self.data_provider != "mock":
                raise ValueError("Mock mode must use mock data connectors.")
            return

        if self.runtime_mode == "dev":
            if not self.enable_dev_mode:
                raise ValueError("Dev mode requires NEXA_ENABLE_DEV_MODE=true.")
            if self.llm_provider not in {"mock", "dev", "dev_gateway"}:
                raise ValueError("Dev mode requires LLM_PROVIDER=mock, dev, or dev_gateway.")
            if self.data_provider not in {"mock", "local_dev", "dev_gateway", "google_dev"}:
                raise ValueError("Dev mode requires an approved development data provider.")
            if self.llm_provider == "dev_gateway" or self.data_provider == "dev_gateway":
                if not self.dev_gateway_base_url:
                    raise ValueError("Dev gateway mode requires NEXA_DEV_GATEWAY_BASE_URL.")
                if not self.dev_gateway_api_key:
                    raise ValueError("Dev gateway mode requires NEXA_DEV_GATEWAY_API_KEY.")
            if self.dev_gateway_llm_payload_format not in {"question", "messages", "chat"}:
                raise ValueError("NEXA_DEV_GATEWAY_LLM_PAYLOAD_FORMAT must be question, messages, or chat.")
            if self.data_provider == "google_dev":
                missing = [
                    name
                    for name, value in {
                        "GOOGLE_APPLICATION_CREDENTIALS": self.google_application_credentials,
                        "NEXA_GA4_PROPERTY_ID": self.ga4_property_id,
                        "NEXA_GCP_PROJECT_ID": self.gcp_project_id,
                        "NEXA_BQ_ALLOWED_DATASET": self.bq_allowed_dataset,
                    }.items()
                    if not value
                ]
                if missing:
                    raise ValueError(f"Google dev mode requires: {', '.join(missing)}.")
            return

        if self.runtime_mode == "enterprise":
            raise NotImplementedError("Enterprise mode is declared but not implemented yet.")

        raise ValueError(f"Unsupported runtime mode: {self.runtime_mode}")


def load_settings(env: Mapping[str, str] | None = None) -> Settings:
    values = env if env is not None else _load_process_environment()
    settings = Settings(
        runtime_mode=values.get("NEXA_RUNTIME_MODE", "mock").strip().lower() or "mock",
        llm_provider=values.get("LLM_PROVIDER", "mock").strip().lower() or "mock",
        data_provider=values.get("DATA_PROVIDER", "mock").strip().lower() or "mock",
        enable_dev_mode=values.get("NEXA_ENABLE_DEV_MODE", "false").strip().lower() == "true",
        dev_gateway_base_url=_clean(values.get("NEXA_DEV_GATEWAY_BASE_URL")),
        dev_gateway_api_key=_clean(values.get("NEXA_DEV_GATEWAY_API_KEY")),
        dev_gateway_api_key_header=values.get("NEXA_DEV_GATEWAY_API_KEY_HEADER", "Authorization").strip()
        or "Authorization",
        dev_gateway_llm_path=values.get("NEXA_DEV_GATEWAY_LLM_PATH", "/chat/completions").strip()
        or "/chat/completions",
        dev_gateway_llm_payload_format=values.get("NEXA_DEV_GATEWAY_LLM_PAYLOAD_FORMAT", "chat").strip().lower()
        or "chat",
        dev_gateway_llm_model=_clean(values.get("NEXA_DEV_GATEWAY_LLM_MODEL")),
        dev_gateway_ga4_path=values.get("NEXA_DEV_GATEWAY_GA4_PATH", "/ga4/report").strip() or "/ga4/report",
        dev_gateway_bigquery_path=values.get("NEXA_DEV_GATEWAY_BIGQUERY_PATH", "/bigquery/query").strip()
        or "/bigquery/query",
        google_application_credentials=_clean(values.get("GOOGLE_APPLICATION_CREDENTIALS")),
        ga4_property_id=_clean(values.get("NEXA_GA4_PROPERTY_ID")),
        gcp_project_id=_clean(values.get("NEXA_GCP_PROJECT_ID")),
        bq_allowed_dataset=_clean(values.get("NEXA_BQ_ALLOWED_DATASET")),
        bq_location=_clean(values.get("NEXA_BQ_LOCATION")),
    )
    settings.validate()
    return settings


def _clean(value: str | None) -> str | None:
    if value is None:
        return None
    cleaned = value.strip()
    return cleaned or None


def _load_process_environment() -> dict[str, str]:
    values = _load_dotenv(Path.cwd() / ".env")
    values.update(os.environ)
    return values


def _load_dotenv(path: Path) -> dict[str, str]:
    if not path.exists():
        return {}

    values: dict[str, str] = {}
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)
        key = key.strip()
        if not key or key.startswith("#"):
            continue

        cleaned_value = value.strip()
        if (
            len(cleaned_value) >= 2
            and cleaned_value[0] == cleaned_value[-1]
            and cleaned_value[0] in {"'", '"'}
        ):
            cleaned_value = cleaned_value[1:-1]
        values[key] = cleaned_value
    return values
