# Enable Dev MCP Gateway Testing

## Summary

Add a development testing layer that makes Nexa testable with the official MCP Inspector and able to simulate future MuleSoft/NesGen-style dependencies through explicit dev-only HTTP gateway adapters.

The change keeps Nexa's approved architecture intact: one MCP entry tool, in-house orchestration, connector and LLM interfaces, mock-first defaults, no public LLMs, and no custom UI.

## Motivation

The initial scaffold proves the internal graph and contracts, but it cannot yet be tested as a real MCP protocol server. It also only uses in-process mock data, which limits validation of real-world integration behaviors such as API keys, base URLs, HTTP errors, timeouts, credential configuration, and connector response parsing.

This change lets the team test Nexa in a realistic local/dev shape before enterprise dependencies are available:

- MCP Inspector validates the MCP server surface.
- A dev gateway simulates MuleSoft and NesGen-style URL/API-key integration.
- Google dev data can be connected through either direct dev connectors or gateway-fronted endpoints.
- Mock remains the default and compliant baseline.

## Scope

- Replace the local MCP server stub with an official MCP SDK server.
- Expose exactly one MCP tool: `ask_data(question: str)`.
- Add a local stdio entrypoint suitable for MCP Inspector.
- Add README instructions for MCP Inspector usage.
- Add explicit dev runtime support for gateway-backed data and LLM adapters.
- Add a dev gateway LLM adapter that makes a chat-style model API call through an approved gateway while keeping prompt construction, intent validation, and parsing inside Nexa.
- Add dev gateway data adapters that mimic MuleSoft-style GA4 and BigQuery endpoints.
- Add optional direct Google dev connectors using service-account credentials for GA4 and BigQuery.
- Add configuration for base URLs, API keys, Google credentials, allowed BigQuery datasets, and GA4 property IDs.
- Add tests for MCP exposure, dev-mode gating, public LLM rejection, gateway request shape, and non-PII aggregated output expectations.

## Non-Goals

- No production MuleSoft integration.
- No production NesGen integration.
- No public LLM integration, even behind a gateway.
- No custom Node, React, or bespoke frontend.
- No Microsoft Copilot or Copilot Studio registration.
- No Snowflake connector.
- No person-level or sensitive data access.
- No routing logic in the MCP layer or gateway.
- No enterprise authentication policies such as mTLS or OAuth client credentials in this change.

## Acceptance Criteria

- MCP Inspector can connect to Nexa locally over stdio.
- MCP Inspector lists only `ask_data`.
- `ask_data()` invokes the existing graph and returns the analytics response contract.
- Mock mode remains the default and requires no external services.
- Dev mode requires `NEXA_ENABLE_DEV_MODE=true`.
- Dev gateway usage requires explicit gateway base URL and API key configuration.
- Direct Google dev usage requires explicit service-account and source configuration.
- Public LLM providers remain rejected by settings and tests.
- Gateway adapters do not perform intent routing; the LLM gateway only exposes a model API boundary and Nexa owns intent prompts, parsing, validation, and routing.
- Connector outputs remain aggregated and marked as non-PII.
- Network failures, auth failures, and malformed responses return controlled errors rather than breaking orchestration unexpectedly.
