# Design

## Architecture

The scaffold keeps the external surface intentionally small:

```txt
MCP ask_data(question)
  -> LangGraph workflow
    -> intent_detection
    -> source_router
    -> request_planner
    -> executor
    -> responder
  -> response + selected MCP UI stub
```

The MCP layer never exposes one tool per data source. It accepts the user question, invokes orchestration, and returns the final response contract.

## Runtime Modes

`mock` is the default mode and must run without enterprise dependencies.

- `mock`: uses `MockLLMClient`, mock GA4 connector, mock BigQuery connector, and synthetic aggregated data.
- `dev`: optional local-only mode for approved local architecture validation. It must never become the default and must not allow sensitive or person-level data.
- `enterprise`: future mode for NesGen and MuleSoft-fronted connectors. This mode is declared but not implemented in this change.

Example environment shape:

```env
NEXA_RUNTIME_MODE=mock
LLM_PROVIDER=mock
DATA_PROVIDER=mock
```

## Contracts

Intent detection returns:

```python
IntentResult:
  intent: str
  confidence: float
  rationale: str
```

Initial intents:

- `traffic_analysis`
- `conversion_analysis`
- `custom_sql_analysis`
- `unknown`

Request planning returns:

```python
RequestPlan:
  source: "ga4" | "bigquery"
  request_type: "api_request" | "sql"
  query_or_payload: dict | str
  explanation: str
```

Connectors return:

```python
DataResult:
  source: str
  request: dict | str
  rows: list[dict]
  metadata:
    is_mock: bool
    contains_pii: bool
    aggregation_level: str
```

Mock results must use:

```python
is_mock = True
contains_pii = False
aggregation_level = "aggregated"
```

## Intent Detection And Routing

Intent detection is separate from routing and is independently testable. The source router consumes `IntentResult` instead of parsing raw questions. This avoids first-match keyword routing and preserves a clear seam for future DeepEval evaluation.

Low-confidence or `unknown` intents short-circuit into a clarification response. They must not be forced into GA4 or BigQuery.

## LLM Boundary

All model access goes through `LLMClient`.

- `MockLLMClient` is implemented and wired by default.
- `DevLLMClient` may exist only as an explicit local-development adapter.
- `NesGenLLMClient` may exist as a placeholder that raises `NotImplementedError`.

No public GPT, Claude, Gemini, or similar client should be implemented or wired.

## Data Boundary

All data access goes through `DataConnector`.

- `GA4Connector` and `BigQueryConnector` provide mock-safe implementations for local execution.
- Future `MuleSoftGA4Connector` and `MuleSoftBigQueryConnector` may be placeholders.
- The graph depends on `DataConnector`, not concrete connector classes.

All mock and local development data must be synthetic or aggregated. Person-level rows, identifiers, emails, user IDs, client IDs, and sensitive business data are disallowed.

## MCP UI Stubs

The scaffold returns a selected UI stub name, such as `chart` or `table`, with compatible data. These are static MCP app stubs and are not a custom frontend.

## Suggested Structure

```txt
src/
  nexa/
    mcp/
      server.py
      tools.py
      ui_apps/
        chart_app.py
        table_app.py
    graph/
      state.py
      graph.py
      nodes/
        intent_detection.py
        source_router.py
        request_planner.py
        executor.py
        responder.py
    connectors/
      base.py
      ga4.py
      bigquery.py
      mulesoft_ga4.py
      mulesoft_bigquery.py
    llm/
      base.py
      mock.py
      dev.py
      nesgen.py
    contracts/
      intent.py
      request_plan.py
      data_result.py
      response.py
    config/
      settings.py
tests/
  test_ask_data_flow.py
  test_intent_detection.py
  test_source_router.py
  test_data_contracts.py
  test_runtime_modes.py
  test_no_public_llm.py
examples/
  run_local.py
```
