-- Stage 00: jobs and ingestion runs.
-- The backend connects as the database owner; RLS with no policies keeps the
-- Data API (anon/authenticated keys) from reading or writing these tables.

create table jobs (
    id                bigint generated always as identity primary key,
    source            text not null,               -- "remotive", "greenhouse:<board>"
    external_id       text not null,
    title             text not null,
    company           text not null,
    location          text,
    url               text not null,
    description_html  text not null,
    description_text  text not null,
    content_hash      text not null,               -- re-extract / re-embed only on change
    published_at      timestamptz,
    first_seen_at     timestamptz not null default now(),
    last_seen_at      timestamptz not null default now(),
    is_active         boolean not null default true,
    search            tsvector generated always as (
        setweight(to_tsvector('simple', coalesce(title, '')), 'A') ||
        setweight(to_tsvector('simple', coalesce(company, '')), 'B') ||
        setweight(to_tsvector('simple', coalesce(description_text, '')), 'C')
    ) stored,
    unique (source, external_id)
);

create index jobs_published_idx on jobs (published_at desc nulls last, id desc);
create index jobs_source_active_idx on jobs (source, is_active);
create index jobs_search_idx on jobs using gin (search);

create table ingestion_runs (
    id           bigint generated always as identity primary key,
    source       text not null,
    started_at   timestamptz not null default now(),
    finished_at  timestamptz,
    status       text not null default 'running' check (status in ('running', 'ok', 'error')),
    fetched      integer not null default 0,
    inserted     integer not null default 0,
    updated      integer not null default 0,
    deactivated  integer not null default 0,
    error        text
);

create index ingestion_runs_source_idx on ingestion_runs (source, started_at desc);

alter table jobs enable row level security;
alter table ingestion_runs enable row level security;
