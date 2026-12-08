# Farol

Copiloto de carreira com IA: coleta vagas de tecnologia, entende o que cada uma pede, compara com o seu currículo e ajuda a montar a candidatura.

Cada etapa do roadmap **Engenharia de IA** adiciona uma camada a este mesmo sistema. O plano completo está no documento do projeto.

| Etapa | Camada | Status |
| --- | --- | --- |
| 00 | API de ingestão de vagas (FastAPI, Postgres, fila) | em andamento |
| 01 | Laboratório de tokens e decodificação | — |
| 02 | Extrator estruturado de vagas | — |
| 03 | Busca semântica e match com currículo | — |
| 04 | RAG sobre vagas e empresas | — |
| 05 | Agente de candidatura (MCP, A2A, humano no loop) | — |
| 06 | Harness de evals com portão no CI | — |
| 07 | Guardrails e red teaming | — |
| 08 | Gateway de modelos e vLLM | — |
| 09 | Fine-tuning QLoRA do extrator | — |
| 10 | Multimodal, grafo de habilidades e produto integrado | — |

## Estrutura

```
src/farol/
  api.py        # FastAPI (Render web service)
  worker.py     # coleta agendada com arq (Render background worker)
  db.py         # acesso ao Postgres (Supabase)
  fontes/       # um adaptador por fonte pública de vagas
supabase/migrations/  # SQL versionado
evals/          # etapa 06
ml/             # etapas 01 e 09 (treino)
docs/adr/       # decisões de arquitetura
```

## Rodando localmente

Precisa de Docker e [uv](https://docs.astral.sh/uv/).

```bash
cp .env.example .env
docker compose up -d db redis          # Postgres com pgvector + Redis
uv sync
uv run uvicorn farol.api:app --reload  # http://localhost:8000/docs
uv run arq farol.worker.WorkerSettings # worker de coleta
```

Para disparar uma coleta na hora:

```bash
uv run python -m farol.coletar_agora
```

## Testes

```bash
uv run ruff check .
uv run pytest
```

## Deploy

- **Banco**: crie um projeto no Supabase e rode `supabase/migrations/*.sql` no SQL editor.
- **API e worker**: `render.yaml` cria os dois serviços no Render. Configure `DATABASE_URL` e `REDIS_URL` no painel.
