from datetime import datetime

import httpx

from farol.models import VagaNova

URL = "https://remotive.com/api/remote-jobs"


def parse_remotive(payload: dict) -> list[VagaNova]:
    vagas = []
    for job in payload.get("jobs", []):
        vagas.append(
            VagaNova(
                fonte="remotive",
                id_externo=str(job["id"]),
                titulo=job["title"],
                empresa=job["company_name"],
                local=job.get("candidate_required_location"),
                url=job["url"],
                descricao=job.get("description") or "",
                publicada_em=datetime.fromisoformat(job["publication_date"])
                if job.get("publication_date")
                else None,
            )
        )
    return vagas


async def coletar_remotive(client: httpx.AsyncClient, categoria: str) -> list[VagaNova]:
    resp = await client.get(URL, params={"category": categoria}, timeout=30)
    resp.raise_for_status()
    return parse_remotive(resp.json())
