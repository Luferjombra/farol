# ADR 0002: Task queue on Postgres (Procrastinate)

- **Status:** accepted (2026-12-08). Supersedes the first draft that used arq + Redis.

## Context

Ingestion runs on a schedule, and stages 05 (agent jobs waiting for human approval) and 08 (batch processing) need background jobs too. arq, the first choice, is in maintenance-only mode as of 2026, and Redis would be a second stateful service to pay for and operate.

## Decision

Use **Procrastinate** on the existing Postgres: periodic tasks (cron), retries, locks and async psycopg 3. Its schema is a regular migration. The worker runs inside the API process (`RUN_WORKER=true`) and connects through Supabase's session pooler, because it holds long-lived connections.

## Consequences

- No Redis. Jobs are rows, visible and queryable next to the data they produce.
- Procrastinate upgrades must add their migration files to `supabase/migrations`.
- If the queue ever needs throughput Postgres cannot give, revisit; nothing in this project is near that.
