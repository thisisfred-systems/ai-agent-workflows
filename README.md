# AI Agent Workflows

A small, independently built reference implementation of an API-backed service-desk assistant.

**Portfolio project by Fred García.** All records are synthetic. This is not Alice, DIAQUIM, or AT&T software and contains no client code or customer data.

## Why this exists

Business agents need more than prompts: they need bounded tools, validated arguments, traceable evidence, and predictable failure behavior. This project separates the language model from deterministic business operations.

## Architecture

```mermaid
flowchart LR
  A[Client or API consumer] --> B[FastAPI]
  B --> C[Bounded orchestrator]
  C --> D[Optional language model]
  D --> C
  C --> E[Read-only tool registry]
  E --> F[Synthetic ticket records]
  F --> E
  E --> C
  C --> B
```

- **Offline mode:** deterministic command routing; no API key or model required. It is deliberately not described as AI inference.
- **Live mode:** optional OpenAI Responses API adapter with function calling, explicit tool schemas and tool output round-trips.
- **Tool layer:** validated ticket lookup and filtered listing, with no write operations or arbitrary execution.
- **API:** JSON requests, request IDs, explicit mode and evidence-bearing tool traces.
- **Tests:** tool validation, read-only behavior, model protocol with a mocked provider, bounded orchestration, and HTTP contract.

## Run locally

Python 3.12 is recommended.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Interactive API docs: http://127.0.0.1:8000/docs

```bash
curl -s http://127.0.0.1:8000/health
curl -s http://127.0.0.1:8000/v1/assist \
  -H 'Content-Type: application/json' \
  -d '{"question":"Show ticket SVC-101"}'
```

Other offline examples: `List open tickets`, `List all tickets`, `Show ticket SVC-999`, `Delete ticket SVC-101` (rejected).

## Optional live model

Set `OPENAI_MODEL` to a model accessible to your OpenAI API account that supports Responses function calling. Set `OPENAI_API_KEY` securely in your environment and restart the server. Use only synthetic data in this demo. API calls may incur charges. Never commit the key or put it in a browser.

Live mode is opt-in; it is not required for testing. The adapter's protocol is tested with mocked responses; real-provider inference has not been verified in this package.

## Tests

```bash
python -m unittest discover -v
```

## Scope and limitations

This is a local reference app, not a production multi-tenant service. It has no authentication, rate limiting, durable database, or production monitoring. Do not expose it publicly without adding those controls. Model instructions are not a security boundary: actual authorization must be implemented in the tool layer. All tools here are read-only and operate on three fictional tickets. Model answers may still contain mistakes; inspect tool evidence. The tool trace is safe only for the synthetic dataset.

## Author

Fred García · [Portfolio](https://thisisfred.com) · [LinkedIn](https://www.linkedin.com/in/fred-garcia-ba72201a6)
