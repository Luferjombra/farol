# Farol

**An AI career copilot, built in public one layer at a time.** Farol collects tech job posts from public APIs, understands what each one asks for, matches them against a CV and helps write the application.

Each stage of the *AI Engineering* roadmap adds one layer to this same system, with tests, an ADR and a measured result. The case studies live in the [portfolio](https://github.com/Luferjombra/portfolio).

| Stage | Layer | Status |
| --- | --- | --- |
| 00 | Job ingestion API: FastAPI, Postgres, queue on Postgres | in progress |
| 01 | Tokens and decoding lab | planned |
| 02 | Structured job extractor + golden set and tracing | planned |
| 03 | Hybrid search and CV matching → **Farol v0** | planned |
| 04 | RAG over jobs and companies, with citations | planned |
| 06 | Eval harness with a CI gate | planned |
| 05 | Application agent: tools, memory, human in the loop, MCP | planned |
| 07 | Threat model, guardrails, red teaming | planned |
| 08 | Model gateway, routing, cost; vLLM benchmark | planned |
| 09 | QLoRA fine-tune of the extractor | planned |
| 10 | Integrated product and architecture write-up | planned |

## Layout

```
packages/core/src/farol/
  api/          FastAPI app, routes, dependencies (API key, rate limit)
  ingestion/    sources/ adapters, service (isolated failures), repository (all SQL)
  tasks.py      Procrastinate queue: periodic collection with retries
packages/core/tests/
  unit/         parsers on recorded payloads, service with respx, API with stubs
  integration/  real Postgres with the real migrations
  contract/     OpenAPI snapshot consumed by the portfolio
supabase/       Supabase CLI config and SQL migrations
docs/adr/       architecture decisions
```

Later stages add `packages/evals` and `packages/ml` as separate workspace members, so training dependencies never reach the API deploy.

## Run locally

Requires [uv](https://docs.astral.sh/uv/) and the [Supabase CLI](https://supabase.com/docs/guides/local-development) (Docker).

```bash
supabase start            # local Postgres 17 + migrations, same as production
cp .env.example .env
uv sync
uv run uvicorn farol.api.app:app --reload        # http://localhost:8000/docs
uv run python -m farol.collect_now               # collect once, right now
uv run procrastinate --app=farol.tasks.app worker  # or RUN_WORKER=true in the API
```

## Tests

```bash
uv run ruff check . && uv run ruff format --check .
uv run pytest                                    # unit + contract
TEST_DATABASE_URL=postgresql://postgres:postgres@127.0.0.1:54322/farol_test uv run pytest
```

Integration tests drop and rebuild the `public` schema of the database you point them at, and refuse any database whose name lacks `test`.

## Deploy

1. Create a Supabase project, then `supabase link` and `supabase db push`.
2. Create the Render service from `render.yaml`. Set `DATABASE_URL` to the **transaction pooler** (port 6543) and `WORKER_DATABASE_URL` to the **session pooler** (port 5432).
3. Set `API_KEYS` and give one key to the portfolio.

## Data sources

Job data comes from the [Remotive public API](https://github.com/remotive-com/remote-jobs-api) and the [Greenhouse Job Board API](https://developers.greenhouse.io/job-board.html). Remotive's terms require crediting Remotive and linking to the original post, and allow at most 4 requests a day; Farol collects twice a day.

## License

MIT
