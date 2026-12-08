# ADR 0001: Stage 00 architecture

- **Status:** accepted (2026-12-08)

## Context

Every later stage (extraction, search, RAG, agents, evals) needs real, fresh job posts. One person runs this at about 5 hours a week, so operations must stay minimal and cheap.

## Decision

- **FastAPI** for the API, as the standard of the Python AI ecosystem.
- **Supabase Postgres** as the only stateful component. Schema lives in `supabase/migrations`, applied by the Supabase CLI locally (`supabase start`) and in production (`supabase db push`). Plain SQL, no ORM: later stages need pgvector and full-text search, which are clearer in SQL.
- **Queue on Postgres with Procrastinate** (see ADR 0002), no Redis.
- **One Render web service** runs the API and the worker.
- **Idempotent ingestion:** unique `(source, external_id)` plus `insert ... on conflict do update`. A `content_hash` tells whether a post really changed, so later stages re-extract and re-embed only what changed.
- **Closed posts:** a job not seen in a successful run of its source becomes `is_active = false`.
- **Failure isolation:** each source runs and fails on its own; every run is recorded in `ingestion_runs`. Only a total outage raises, so the queue retries.
- **Security:** RLS on every table with no policies, so Supabase's public API keys cannot read or write them; the backend connects as the owner. The API takes API keys and a per-client rate limit, because the public portfolio will call endpoints that cost money from stage 02 on.
- **Supabase pooler:** server-side prepared statements are disabled (`prepare_threshold=None`) because the transaction pooler cannot keep them.

## Consequences

- A single service and a single database to operate; the free tiers cover development.
- The in-memory rate limit only holds for one instance; revisit if the API scales out.
