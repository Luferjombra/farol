"""Dispara uma coleta imediata, sem passar pela fila: `python -m farol.coletar_agora`."""

import asyncio

from farol.worker import coletar_vagas, shutdown, startup


async def main() -> None:
    ctx: dict = {}
    await startup(ctx)
    try:
        print(await coletar_vagas(ctx))
    finally:
        await shutdown(ctx)


if __name__ == "__main__":
    asyncio.run(main())
