"""Worker arq: coleta vagas das fontes públicas de forma agendada e idempotente."""

import logging

import httpx
from arq import cron
from arq.connections import RedisSettings

from farol.config import get_settings
from farol.db import criar_pool, salvar_vagas
from farol.fontes import coletar_greenhouse, coletar_remotive

log = logging.getLogger("farol.worker")


async def coletar_vagas(ctx: dict) -> dict:
    settings = get_settings()
    resultado: dict[str, int] = {}
    async with httpx.AsyncClient(headers={"User-Agent": "farol-bot/0.1"}) as client:
        lotes = {}
        try:
            lotes["remotive"] = await coletar_remotive(client, settings.remotive_categoria)
        except httpx.HTTPError as exc:  # uma fonte fora do ar não derruba as outras
            log.warning("remotive falhou: %s", exc)
        for board in filter(None, (b.strip() for b in settings.greenhouse_boards.split(","))):
            try:
                lotes[f"greenhouse:{board}"] = await coletar_greenhouse(client, board)
            except httpx.HTTPError as exc:
                log.warning("greenhouse %s falhou: %s", board, exc)
    for nome, vagas in lotes.items():
        resultado[nome] = await salvar_vagas(ctx["pool"], vagas)
    log.info("coleta concluída: %s", resultado)
    return resultado


async def startup(ctx: dict) -> None:
    ctx["pool"] = criar_pool(get_settings().database_url)
    await ctx["pool"].open()


async def shutdown(ctx: dict) -> None:
    await ctx["pool"].close()


class WorkerSettings:
    functions = (coletar_vagas,)
    cron_jobs = (cron(coletar_vagas, hour={6, 18}, minute=0, max_tries=3),)
    on_startup = startup
    on_shutdown = shutdown
    redis_settings = RedisSettings.from_dsn(get_settings().redis_url)
