# Initial Nexa MCP + LangGraph Scaffold

## Summary

Create the initial local scaffold for Nexa, a multi-source conversational analytics agent for GA4 and BigQuery. The scaffold exposes one MCP entry tool, routes requests through an in-house LangGraph workflow, uses mock-safe LLM and data implementations by default, and returns a response with a selected MCP UI stub.

This is an early-stage architecture validation change, not a production integration.

## Motivation

Nexa needs a runnable foundation that proves the approved architecture before enterprise dependencies are available. NesGen access is currently blocked, data sources are not yet exposed through MuleSoft, and Microsoft registration paths are not ready. The scaffold lets the team validate contracts, orchestration boundaries, and safety constraints without skipping ahead.

## Scope

- Add an MCP server surface with a single `ask_data(question: str)` entry tool.
- Add static MCP UI stubs for chart and table responses.
- Add a LangGraph workflow with these nodes: `intent_detection`, `source_router`, `request_planner`, `executor`, and `responder`.
- Add structured contracts for intent detection, request planning, data results, and responses.
- Add `LLMClient` and `DataConnector` interfaces.
- Add `MockLLMClient` as the default active LLM implementation.
- Add mock-safe GA4 and BigQuery connectors behind the `DataConnector` interface.
- Add placeholders for future NesGen and MuleSoft implementations without wiring them into default execution.
- Add runtime configuration for `mock`, `dev`, and future `enterprise` modes.
- Add tests that protect the main architecture and compliance constraints.
- Add a local example that runs end-to-end using mock synthetic aggregated data.

## Non-Goals

- No real NesGen integration.
- No public LLM integration.
- No production data access.
- No MuleSoft Flex Gateway exposure.
- No Snowflake connector.
- No custom Node, React, or other bespoke frontend.
- No Microsoft Copilot or Copilot Studio registration.
- No dynamic production MCP UI rendering.
- No DeepEval scenario suite in this initial change.

## Acceptance Criteria

- `ask_data(question: str)` is the only MCP tool exposed for analytics questions.
- `ask_data()` invokes the LangGraph workflow rather than routing at the MCP layer.
- Intent detection is a first-class testable node that returns structured output.
- Source routing consumes `IntentResult` and does not independently keyword-match the raw question.
- GA4 and BigQuery access is behind `DataConnector`.
- LLM access is behind `LLMClient`.
- `MockLLMClient` is the default active LLM implementation.
- Mock data is synthetic or aggregated and marked as non-PII.
- Unknown or low-confidence intent returns a safe clarification response.
- The response selects either the chart or table UI stub.
- Local execution works without NesGen, MuleSoft, Microsoft registration, or production data access.
- Tests cover the architecture and safety constraints listed in `tasks.md`.
