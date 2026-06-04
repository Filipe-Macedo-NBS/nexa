# Nexa

Nexa is a local scaffold for a multi-source conversational analytics agent. It exposes one MCP-facing entry tool, `ask_data(question)`, and keeps orchestration in the backend.

This scaffold is intentionally mock-first:

- No public LLMs are wired.
- `MockLLMClient` is the default.
- Data is synthetic, aggregated, and marked as non-PII.
- MuleSoft, NesGen, Snowflake, and Microsoft registration are future integrations.
- No custom UI is included; chart and table outputs are MCP UI stubs.

## Local Run

From the project root:

```powershell
python examples/run_local.py
```

Run tests:

```powershell
python -m unittest discover -s tests
```

Optional editable install:

```powershell
python -m pip install -e .
```

You can also create a private `.env` file in the project root. Nexa loads it
automatically when running from this folder, and real shell environment
variables override `.env` values.

## MCP Inspector

After installing the project, run the official MCP Inspector against Nexa's
stdio server:

```powershell
npx -y @modelcontextprotocol/inspector python -m nexa.mcp.server
```

Inspector should show one tool only:

```txt
ask_data(question: string)
```

Use mock mode first. Do not print application logs to stdout while running over
stdio, because stdout is reserved for MCP protocol messages.

## Runtime Configuration

Default mock mode:

```env
NEXA_RUNTIME_MODE=mock
LLM_PROVIDER=mock
DATA_PROVIDER=mock
```

Development mode must be explicit:

```env
NEXA_RUNTIME_MODE=dev
NEXA_ENABLE_DEV_MODE=true
LLM_PROVIDER=mock
DATA_PROVIDER=mock
```

Gateway-backed dev simulation:

```env
NEXA_RUNTIME_MODE=dev
NEXA_ENABLE_DEV_MODE=true
LLM_PROVIDER=dev_gateway
DATA_PROVIDER=dev_gateway
NEXA_DEV_GATEWAY_BASE_URL=https://example.dev-gateway.local
NEXA_DEV_GATEWAY_API_KEY=...
NEXA_DEV_GATEWAY_LLM_PATH=/chat/completions
NEXA_DEV_GATEWAY_LLM_PAYLOAD_FORMAT=chat
NEXA_DEV_GATEWAY_LLM_MODEL=nexa-intent-dev
```

The dev gateway LLM adapter can call a normal chat-style model API. Nexa owns
the intent prompt, allowed intents, validation, parsing, routing, planning, and
response composition. The gateway should only provide the approved model API
boundary: URL, credentials, governance, and forwarding to a deterministic mock
or approved internal service.

With `NEXA_DEV_GATEWAY_LLM_PAYLOAD_FORMAT=chat`, Nexa will send:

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

The endpoint may return a chat-completions style response:

```json
{
  "choices": [
    {
      "message": {
        "content": "{\"intent\":\"traffic_analysis\",\"confidence\":0.9,\"rationale\":\"The question asks for aggregated traffic metrics.\"}"
      }
    }
  ]
}
```

For backward compatibility, the adapter also accepts a direct structured intent
result:

```json
{
  "intent": "traffic_analysis",
  "confidence": 0.9,
  "rationale": "The question asks for aggregated traffic metrics."
}
```

Direct Google dev data, still with mock LLM:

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

Install optional Google client libraries only when using direct Google dev data:

```powershell
python -m pip install -e ".[google-dev]"
```

The dev gateway may mimic MuleSoft and NesGen with URL/API-key contracts, but it
must use deterministic mocks or approved internal services only. Do not hide a
public LLM behind the gateway.

Enterprise mode is declared for the future but not executable in this scaffold.
