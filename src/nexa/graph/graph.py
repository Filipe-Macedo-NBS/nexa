from __future__ import annotations

from dataclasses import dataclass

from nexa.config.settings import Settings, load_settings
from nexa.connectors.base import DataConnector
from nexa.connectors.bigquery import BigQueryConnector
from nexa.connectors.dev_gateway import DevGatewayBigQueryConnector, DevGatewayGA4Connector
from nexa.connectors.ga4 import GA4Connector
from nexa.connectors.google_bigquery import GoogleBigQueryConnector
from nexa.connectors.google_ga4 import GoogleGA4Connector
from nexa.contracts.response import AnalyticsResponse
from nexa.graph.nodes.executor import execute_request
from nexa.graph.nodes.intent_detection import detect_intent
from nexa.graph.nodes.request_planner import plan_request
from nexa.graph.nodes.responder import build_response
from nexa.graph.nodes.source_router import route_source
from nexa.graph.state import GraphState
from nexa.llm.base import LLMClient
from nexa.llm.dev import DevLLMClient
from nexa.llm.dev_gateway import DevGatewayLLMClient
from nexa.llm.mock import MockLLMClient


@dataclass(frozen=True)
class NexaGraph:
    llm_client: LLMClient
    connectors: dict[str, DataConnector]

    node_order: tuple[str, ...] = (
        "intent_detection",
        "source_router",
        "request_planner",
        "executor",
        "responder",
    )

    def run(self, question: str) -> AnalyticsResponse:
        state = GraphState(question=question)
        state.intent_result = detect_intent(state.question, self.llm_client)
        state.source = route_source(state.intent_result)

        if state.source is not None:
            state.request_plan = plan_request(state.question, state.intent_result, state.source)
            state.data_result = execute_request(state.request_plan, self.connectors)

        state.response = build_response(state)
        return state.response


def build_default_graph(settings: Settings | None = None) -> NexaGraph:
    active_settings = settings or load_settings()
    active_settings.validate()

    return NexaGraph(
        llm_client=_build_llm_client(active_settings),
        connectors=_build_connectors(active_settings),
    )


def _build_llm_client(settings: Settings) -> LLMClient:
    if settings.llm_provider == "mock":
        return MockLLMClient()
    if settings.llm_provider == "dev_gateway":
        return DevGatewayLLMClient(settings)
    if settings.llm_provider == "dev":
        return DevLLMClient()
    raise ValueError(f"Unsupported LLM provider: {settings.llm_provider}")


def _build_connectors(settings: Settings) -> dict[str, DataConnector]:
    if settings.data_provider in {"mock", "local_dev"}:
        return {
            "ga4": GA4Connector(),
            "bigquery": BigQueryConnector(),
        }
    if settings.data_provider == "dev_gateway":
        return {
            "ga4": DevGatewayGA4Connector(settings),
            "bigquery": DevGatewayBigQueryConnector(settings),
        }
    if settings.data_provider == "google_dev":
        return {
            "ga4": GoogleGA4Connector(settings),
            "bigquery": GoogleBigQueryConnector(settings),
        }
    raise ValueError(f"Unsupported data provider: {settings.data_provider}")
