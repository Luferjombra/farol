from datetime import datetime

import httpx

from farol.models import VagaNova

URL = "https://boards-api.greenhouse.io/v1/boards/{board}/jobs?content=true"


def parse_greenhouse(board: str, payload: dict) -> list[VagaNova]:
    vagas = []
    for job in payload.get("jobs", []):
        vagas.append(
            VagaNova(
                fonte="greenhouse",
                id_externo=f"{board}:{job['id']}",
                titulo=job["title"],
                empresa=board,
                local=(job.get("location") or {}).get("name"),
                url=job["absolute_url"],
                descricao=job.get("content") or "",
                publicada_em=datetime.fromisoformat(job["updated_at"]) if job.get("updated_at") else None,
            )
        )
    return vagas


async def coletar_greenhouse(client: httpx.AsyncClient, board: str) -> list[VagaNova]:
    resp = await client.get(URL.format(board=board), timeout=30)
    resp.raise_for_status()
    return parse_greenhouse(board, resp.json())
