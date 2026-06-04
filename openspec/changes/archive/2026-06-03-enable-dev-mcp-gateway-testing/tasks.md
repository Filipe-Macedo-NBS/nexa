# Tasks

## 1. MCP Inspector Server

- [x] Add the official Python MCP SDK dependency.
- [x] Replace `MCPServerStub` with a real MCP server implementation.
- [x] Register exactly one MCP tool: `ask_data(question: str)`.
- [x] Return analytics output as structured MCP tool content.
- [x] Add a `python -m nexa.mcp.server` stdio entrypoint.
- [x] Ensure stdio execution does not log application messages to stdout.
- [x] Add README instructions for MCP Inspector.

## 2. Runtime Configuration

- [x] Add settings for `NEXA_DEV_GATEWAY_BASE_URL`.
- [x] Add settings for `NEXA_DEV_GATEWAY_API_KEY`.
- [x] Add settings for optional gateway paths for LLM, GA4, and BigQuery.
- [x] Add settings for `NEXA_DEV_GATEWAY_LLM_PAYLOAD_FORMAT=chat` and optional `NEXA_DEV_GATEWAY_LLM_MODEL`.
- [x] Add settings for `GOOGLE_APPLICATION_CREDENTIALS`, `NEXA_GA4_PROPERTY_ID`, `NEXA_GCP_PROJECT_ID`, `NEXA_BQ_ALLOWED_DATASET`, and `NEXA_BQ_LOCATION`.
- [x] Allow `LLM_PROVIDER=dev_gateway` only in explicit dev mode.
- [x] Allow `DATA_PROVIDER=dev_gateway` only in explicit dev mode.
- [x] Allow `DATA_PROVIDER=google_dev` only in explicit dev mode.
- [x] Keep mock mode as the default.
- [x] Keep enterprise mode declared but not executable.

## 3. Dev Gateway LLM Client

- [x] Add a `DevGatewayLLMClient` behind the `LLMClient` interface.
- [x] Send intent detection requests as a Nexa-owned chat prompt to the configured gateway LLM endpoint.
- [x] Parse gateway responses into `IntentResult`.
- [x] Parse chat-completions `choices[0].message.content` JSON into `IntentResult`.
- [x] Fall back to `unknown` when model output is not valid structured intent JSON.
- [x] Add timeout and HTTP error handling.
- [x] Preserve public LLM provider rejection.
- [x] Document that the gateway must use deterministic mocks or approved internal services only.

## 4. Dev Gateway Data Connectors

- [x] Add a shared dev gateway HTTP helper for API-key requests.
- [x] Add `DevGatewayGA4Connector` behind the `DataConnector` interface.
- [x] Add `DevGatewayBigQueryConnector` behind the `DataConnector` interface.
- [x] Send planned GA4 requests to the configured gateway GA4 endpoint.
- [x] Send planned BigQuery SQL requests to the configured gateway BigQuery endpoint.
- [x] Parse gateway responses into `DataResult`.
- [x] Preserve trace IDs in metadata when supplied.
- [x] Handle auth failures, rate limits, server errors, malformed responses, and timeouts.

## 5. Direct Google Dev Connectors

- [x] Add optional Google Analytics Data API dependency guidance.
- [x] Add optional BigQuery client dependency guidance.
- [x] Add `GoogleGA4Connector` for explicit dev mode.
- [x] Add `GoogleBigQueryConnector` for explicit dev mode.
- [x] Enforce configured GA4 property ID.
- [x] Enforce configured BigQuery project/dataset allowlist.
- [x] Ensure outputs remain aggregated and marked as non-PII.
- [x] Reject person-level fields and disallowed datasets.

## 6. Graph Wiring

- [x] Update `build_default_graph()` or add a graph factory that selects clients/connectors from settings.
- [x] Keep MCP-layer routing absent.
- [x] Keep source routing inside the graph.
- [x] Keep gateway routing absent.
- [x] Ensure `mock` mode still builds without external dependencies or credentials.

## 7. Tests

- [x] Test MCP server exposes only `ask_data`.
- [x] Test `ask_data` still runs end-to-end in mock mode.
- [x] Test MCP server entrypoint can be imported without external credentials.
- [x] Test dev mode rejects missing `NEXA_ENABLE_DEV_MODE=true`.
- [x] Test dev gateway mode rejects missing base URL or API key.
- [x] Test direct Google dev mode rejects missing required Google settings.
- [x] Test public LLM providers remain rejected.
- [x] Test gateway LLM response parsing.
- [x] Test gateway data response parsing.
- [x] Test gateway HTTP error handling.
- [x] Test aggregate/non-PII metadata remains enforced.

## 8. Manual Validation

- [x] Run the unit test suite.
- [x] Run MCP Inspector against mock mode.
- [x] Call `ask_data` with a traffic question in Inspector.
- [x] Call `ask_data` with a conversion question in Inspector.
- [x] Call `ask_data` with a SQL-style question in Inspector.
- [x] Call `ask_data` with an unknown question in Inspector.
- [x] Run MCP Inspector against dev gateway mode.
- [x] Optionally run MCP Inspector against direct Google dev data mode.
- [x] Confirm no production data, production MuleSoft, production NesGen, Snowflake, Microsoft registration, public LLM, or custom UI is included.
