# ADR 0001: arquitetura da etapa 00

**Status**: aceita

## Contexto

O Farol precisa de uma base de vagas reais e atualizadas para todas as etapas seguintes (extração, busca, RAG, agentes, evals).

## Decisão

- **FastAPI** para a API, por ser o padrão do ecossistema Python de IA.
- **Postgres no Supabase** com **pgvector** já habilitado: um banco para dados relacionais e, a partir da etapa 03, vetores.
- **Worker separado com arq + Redis** para a coleta, agendado duas vezes por dia, com até 3 tentativas.
- **Idempotência** pela chave única `(fonte, id_externo)` e `insert ... on conflict do update`: rodar a coleta duas vezes não duplica vagas.
- **Uma fonte fora do ar não derruba as outras**: cada adaptador falha isoladamente e é registrado em log.
- Fontes iniciais: API pública da Remotive e boards públicos do Greenhouse.

## Consequências

- Dois serviços para operar (API e worker), em troca de a coleta nunca competir com as requisições da API.
- A próxima melhoria natural é registrar cada execução da coleta numa tabela para medir falhas por fonte.
