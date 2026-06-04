from __future__ import annotations

from typing import Any

from nexa.graph.graph import NexaGraph, build_default_graph


def ask_data(question: str, graph: NexaGraph | None = None) -> dict[str, Any]:
    active_graph = graph or build_default_graph()
    return active_graph.run(question).to_dict()


ANALYTICS_TOOLS = {
    "ask_data": ask_data,
}


def analytics_tool_names() -> list[str]:
    return list(ANALYTICS_TOOLS)
