# governed-data-agent

A governed analytics agent for business databases on Postgres. Ask a question in plain English ("which projects are over budget this quarter?"); the agent writes SQL, runs it on a read-only connection, draws a chart and explains the answer. On top of that text-to-SQL spine, each layer adds one capability with its own evals: a semantic layer (metric definitions, glossary, approved joins), a trust layer (per-user row scope enforced by Postgres row-level security, column redaction, SQL checks, audit log, leak tests per role), an MCP package, and routing between a small local model and an API model, with cost and latency measured before and after. It is built and evaluated on Odoo's public demo data.

**Status:** early. Two pieces so far:
- A streamed hello-world call to the model API, logged with tokens in and out (including reasoning tokens), time to first event, time to first text, total latency and the provider's server-side latency.
- Question → SQL in one call (in progress): schema-constrained JSON output (`sql`, `tables`, `cannot_answer`), then checks in order: the reply finished and parses as JSON, it matches the schema, the SQL parses as exactly one statement, and the SQL is read-only on allowed tables.

## Run it locally

Requires [uv](https://docs.astral.sh/uv/) and credentials for one model provider: Amazon Bedrock, or Groq (OpenAI-compatible API).

```bash
cp .env.example .env      # set PROVIDER and that provider's credentials; .env is git-ignored
uv run python scripts/hello_model.py
```

Each call is appended to `logs/calls.csv`.

```bash
uv run python scripts/ask.py   # question -> SQL smoke test; logs/ask_calls.csv, logs/ask_reasoning.jsonl
uv run pytest                  # tests; no model calls
```

## How it is built

Python with uv. Models through Amazon Bedrock's Converse API, with Groq's OpenAI-compatible API as an alternative provider during development. Built with AI assistance: the author designs each piece and reviews every line; parts of the code are AI-written.

### Components (question → SQL)

| Module | Role |
|---|---|
| `records.py` | Data passed between parts: `ModelReply`, `Answer`, `CheckResult`, `GenerationResult` |
| `llm.py` | `ModelClient` interface; `GroqClient` (Bedrock client to follow) |
| `prompt.py` | `PromptBuilder`: question → chat messages; the schema slice and allowed tables |
| `answer.py` | The answer's JSON Schema (strict); `AnswerParser` checks the reply finished, parses, and matches it |
| `validate.py` | `SqlCheck` interface; `ParsesCheck` (one valid statement), `SafeCheck` (read-only, allowed tables); `SqlValidator` runs them in order |
| `generator.py` | `SqlGenerator`: prompt → model → parser → validator, one `GenerationResult` per question |
