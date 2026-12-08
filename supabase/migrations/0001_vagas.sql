-- Etapa 00: tabela de vagas. pgvector já fica habilitado para a etapa 03.
create extension if not exists vector;

create table if not exists vagas (
    id            bigint generated always as identity primary key,
    fonte         text not null,
    id_externo    text not null,
    titulo        text not null,
    empresa       text not null,
    local         text,
    url           text not null,
    descricao     text not null,
    publicada_em  timestamptz,
    coletada_em   timestamptz not null default now(),
    unique (fonte, id_externo)
);

create index if not exists vagas_publicada_em_idx on vagas (publicada_em desc);
