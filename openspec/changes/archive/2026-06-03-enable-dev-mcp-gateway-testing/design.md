# Design

## Architecture

This change adds a testable external protocol boundary while preserving the internal architecture:

```txt
MCP Inspector
  -> Nexa MCP server
    -> ask_data(question)
      -> LangGraph workflow
        -> intent_detection
        -> source_router
        -> request_planner
        -> executor
        -> responder
      -> response + selected MCP UI stub metadata
```

Dev dependency simulation uses the same backend interfaces:

```txt
Nexa backend
  -> LLMClient
      -> MockLLMClient              default
      -> DevGatewayLLMClient        dev-only chat-style gateway model call

  -> DataConnector
      -> GA4Connector               default mock
      -> BigQueryConnector          default mock
      -> DevGatewayGA4Connector     dev-only MuleSoft mimic
      -> DevGatewayBigQueryConnector dev-only MuleSoft mimic
      -> GoogleGA4Connector         optional direct dev connector
      -> GoogleBigQueryConnector    optional direct dev connector
```

The gateway is treated as a development simulator. It may mimic URL/API-key integration, response contracts, auth failures, rate limits, and timeouts. It must not own source routing or orchestration.

## MCP Server

Use the official Python MCP SDK to expose a real MCP server.

The MCP layer remains minimal:

```txt
Tool: ask_data
Input:
  question: string
Output:
  analytics response as structured content
```

The server should support local stdio execution for Inspector:

```powershell
npx -y @modelcontextprotocol/inspector python -m nexa.mcp.server
```

The server must not log normal application messages to stdout when using stdio. Diagnostic logging should go to stderr or a configured logger that does not corrupt protocol messages.

## Runtime Modes

Mock remains the default:

```env
NEXA_RUNTIME_MODE=mock
LLM_PROVIDER=mock
DATA_PROVIDER=mock
```

Dev gateway mode:

```env
NEXA_RUNTIME_MODE=dev
NEXA_ENABLE_DEV_MODE=true
LLM_PROVIDER=dev_gateway
DATA_PROVIDER=dev_gateway
NEXA_DEV_GATEWAY_BASE_URL=https://example.dev-gateway.local
NEXA_DEV_GATEWAY_API_KEY=...
```

Direct Google dev data mode:

```env
NEXA_RUNTIME_MODE=dev
NEXA_ENABLE_DEV_MODE=true
LLM_PROVIDER=mock
DATA_PROVIDER=google_dev
GOOGLE_APPLICATION_CREDENTIALS=C:\secure\nexa-dev-sa.json
NEXA_GA4_PROPERTY_ID=123456789
NEXA_GCP_PROJECT_ID=my-dev-project
NEXA_BQ_ALLOWED_DATASET=nexa_dev_analytics
NEXA_BQ_LOCATION=EU
```

An internal NesGen-style dev endpoint may be added through the gateway shape if it is not a public LLM provider. Nexa sends a normal chat-style request and owns the intent classification prompt, allowed intents, output parser, validation, source routing, planning, and response composition:

```env
LLM_PROVIDER=dev_gateway
NEXA_DEV_GATEWAY_LLM_PATH=/chat/completions
NEXA_DEV_GATEWAY_LLM_PAYLOAD_FORMAT=chat
NEXA_DEV_GATEWAY_LLM_MODEL=nexa-intent-dev
```

## Dev Gateway Contract

The gateway should mimic enterprise-style dependency boundaries with simple HTTP contracts.

Recommended endpoints:

```txt
POST /chat/completions
POST /ga4/report
POST /bigquery/query
```

The LLM endpoint is a model API boundary, not an intent capability endpoint. For `NEXA_DEV_GATEWAY_LLM_PAYLOAD_FORMAT=chat`, Nexa sends system and user messages that instruct the model to return strict JSON:

```json
{
  "model": "nexa-intent-dev",
  "messages": [
    {
      "role": "system",
      "content": "Nexa-owned intent classification instructions"
    },
    {
      "role": "user",
      "content": "Question plus allowed intents and JSON schema"
    }
  ]
}
```

Nexa accepts either a direct JSON object or a chat-completions style response whose `choices[0].message.content` is JSON:

```json
{
  "choices": [
    {
      "message": {
        "content": "{\"intent\":\"traffic_analysis\",\"confidence\":0.9,\"rationale\":\"The question asks for traffic metrics.\"}"
      }
    }
  ]
}
```

If the model output is missing, malformed, names an unsupported intent, has confidence outside `0..1`, or lacks a short rationale, Nexa returns `IntentResult(intent="unknown", confidence=0.0, rationale="The model did not return a valid structured classification.")`.

Common request behavior:

- Send API key in a configured header, defaulting to `Authorization: Bearer <key>`.
- Send JSON payloads only.
- Set reasonable timeouts.
- Include a correlation ID when available.

Common response behavior:

- Parse successful JSON responses into existing Nexa contracts.
- Treat `401`, `403`, `429`, `500`, and timeout cases as controlled connector/client failures.
- Preserve gateway trace IDs in metadata when supplied.

The gateway must not choose GA4 versus BigQuery. Nexa's `source_router` continues to own that decision.
The gateway must not decide intent, routing, planning, or response composition.

## Google Dev Connectors

Direct Google dev connectors are optional and explicit. They are useful when validating real GA4 and BigQuery query execution before MuleSoft exposure exists.

GA4 connector:

- Uses Google Analytics Data API.
- Authenticates through service-account credentials.
- Reads only the configured property.
- Requests aggregate dimensions and metrics only.
- Rejects or avoids person-level dimensions, user identifiers, client IDs, emails, or event parameters that could contain sensitive values.

BigQuery connector:

- Uses Google Cloud BigQuery client libraries.
- Authenticates through service-account credentials.
- Limits queries to an allowed project/dataset or authorized views.
- Applies a maximum bytes billed setting where possible.
- Runs aggregate-only SQL generated by the existing planner or a constrained dev planner.
- Rejects queries that reference disallowed datasets or person-level fields.

## LLM Policy

No public LLM provider is allowed.

Accepted dev LLM shapes:

- `mock`: deterministic local `MockLLMClient`.
- `dev_gateway`: URL/API-key client that calls an approved chat-style model endpoint and parses strict JSON inside Nexa.

Rejected shapes:

- OpenAI
- Anthropic
- Claude
- Gemini
- Google public LLM APIs
- Azure OpenAI
- Any public LLM hidden behind the dev gateway

The code cannot technically prove what a private gateway calls internally, so the configuration and documentation must state that the gateway is approved only when it uses deterministic mocks or internal approved services.

## Testing Strategy

Unit tests:

- Settings reject public LLM providers.
- Dev mode requires explicit enablement.
- Dev gateway provider requires base URL and API key.
- Direct Google dev provider requires explicit Google configuration.
- MCP tool registry exposes only `ask_data`.
- Gateway adapters build expected request payloads and headers.
- Gateway adapters handle `401`, `403`, `429`, `500`, malformed JSON, and timeout behavior.
- Google dev connectors enforce aggregate/non-PII guardrails.

Manual validation:

- Run local MCP Inspector.
- Call `ask_data` with traffic, conversion, SQL-style, and unknown questions.
- Run against mock mode.
- Run against dev gateway mode.
- Optionally run against direct Google dev data mode.
