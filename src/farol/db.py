from psycopg.rows import dict_row
from psycopg_pool import AsyncConnectionPool

from farol.models import Vaga, VagaNova

UPSERT = """
insert into vagas (fonte, id_externo, titulo, empresa, local, url, descricao, publicada_em)
values (%(fonte)s, %(id_externo)s, %(titulo)s, %(empresa)s, %(local)s, %(url)s,
        %(descricao)s, %(publicada_em)s)
on conflict (fonte, id_externo) do update set
    titulo = excluded.titulo,
    local = excluded.local,
    descricao = excluded.descricao,
    publicada_em = excluded.publicada_em
returning (xmax = 0) as inserida
"""


def criar_pool(database_url: str) -> AsyncConnectionPool:
    return AsyncConnectionPool(database_url, open=False, kwargs={"row_factory": dict_row})


async def salvar_vagas(pool: AsyncConnectionPool, vagas: list[VagaNova]) -> int:
    """Insere ou atualiza vagas. Devolve quantas eram novas (idempotente)."""
    novas = 0
    async with pool.connection() as conn:
        for vaga in vagas:
            cur = await conn.execute(UPSERT, vaga.model_dump())
            row = await cur.fetchone()
            novas += int(bool(row and row["inserida"]))
    return novas


async def listar_vagas(pool: AsyncConnectionPool, limite: int, busca: str | None) -> list[Vaga]:
    sql = "select * from vagas"
    params: dict = {"limite": limite}
    if busca:
        sql += " where titulo ilike %(busca)s or empresa ilike %(busca)s"
        params["busca"] = f"%{busca}%"
    sql += " order by publicada_em desc nulls last limit %(limite)s"
    async with pool.connection() as conn:
        cur = await conn.execute(sql, params)
        return [Vaga(**row) for row in await cur.fetchall()]
