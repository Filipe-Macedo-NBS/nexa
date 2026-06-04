# Tasks

## 1. Project Scaffold

- [x] Create the Python package structure under `src/nexa/`.
- [x] Add a minimal project configuration for local install and test execution.
- [x] Add `README.md` instructions for mock-mode local execution.

## 2. Contracts

- [x] Add `IntentResult`.
- [x] Add `RequestPlan`.
- [x] Add `DataResult`.
- [x] Add the final analytics response contract.

## 3. Runtime Configuration

- [x] Add settings for `NEXA_RUNTIME_MODE`, `LLM_PROVIDER`, and `DATA_PROVIDER`.
- [x] Default runtime mode to `mock`.
- [x] Ensure `dev` mode requires explicit configuration.
- [x] Declare future `enterprise` mode without making it executable in this change.

## 4. LLM Boundary

- [x] Add the `LLMClient` interface.
- [x] Implement `MockLLMClient`.
- [x] Add a guarded optional `DevLLMClient` only if needed for local development.
- [x] Add a non-wired `NesGenLLMClient` placeholder that raises `NotImplementedError`.
- [x] Add guardrails that prevent public LLM providers from being active in mock mode.

## 5. Data Connectors

- [x] Add the `DataConnector` interface.
- [x] Implement mock-safe `GA4Connector`.
- [x] Implement mock-safe `BigQueryConnector`.
- [x] Add future MuleSoft connector placeholders without wiring them into local execution.
- [x] Ensure all mock connector outputs use non-PII aggregated metadata.

## 6. LangGraph Workflow

- [x] Add graph state.
- [x] Add `intent_detection` node.
- [x] Add `source_router` node.
- [x] Add `request_planner` node.
- [x] Add `executor` node.
- [x] Add `responder` node.
- [x] Wire the graph in the required node order.
- [x] Ensure low-confidence or unknown intent returns a clarification response.

## 7. MCP Surface And UI Stubs

- [x] Add MCP server entrypoint.
- [x] Expose one analytics tool: `ask_data(question: str)`.
- [x] Ensure data-source routing does not leak into the MCP surface.
- [x] Add static chart UI stub.
- [x] Add static table UI stub.
- [x] Return selected UI stub information with the final response.

## 8. Local Example

- [x] Add `examples/run_local.py`.
- [x] Demonstrate a mock traffic question returning a chart response.
- [x] Demonstrate an unknown question returning a clarification response.

## 9. Tests

- [x] Test `ask_data()` runs end-to-end with mock data.
- [x] Test intent detection returns structured `IntentResult`.
- [x] Test source routing consumes `IntentResult`.
- [x] Test routing is not first-match keyword routing.
- [x] Test connectors implement `DataConnector`.
- [x] Test connector outputs match `DataResult`.
- [x] Test no public LLM client is active in mock mode.
- [x] Test `MockLLMClient` is the default active LLM implementation.
- [x] Test `DevLLMClient`, if present, is only enabled through explicit local development configuration.
- [x] Test mock data is marked as non-PII and aggregated.
- [x] Test unknown or low-confidence intent returns a clarification response.
- [x] Test future NesGen adoption does not require graph changes.

## 10. Validation

- [x] Run the local example.
- [x] Run the test suite.
- [x] Confirm no production data, MuleSoft integration, NesGen integration, Snowflake integration, or custom UI is included.
