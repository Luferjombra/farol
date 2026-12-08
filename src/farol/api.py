from contextlib import asynccontextmanager

from fastapi import FastAPI, Query, Request
from fastapi.middleware.cors import CORSMiddleware

from farol.config import get_settings
from farol.db import criar_pool, listar_vagas
from farol.models import Vaga


@asynccontextmanager
async def lifespan(app: FastAPI):
    pool = criar_pool(get_settings().database_url)
    await pool.open()
    app.state.pool = pool
    yield
    await pool.close()


def create_app(use_lifespan: bool = True) -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="Farol API",
        version="0.1.0",
        description="Copiloto de carreira com IA. Um módulo por etapa do roadmap.",
        lifespan=lifespan if use_lifespan else None,
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[o.strip() for o in settings.cors_origins.split(",") if o.strip()],
        allow_methods=["GET", "POST"],
        allow_headers=["*"],
    )

    @app.get("/health")
    async def health() -> dict:
        return {"status": "ok"}

    @app.get("/vagas", response_model=list[Vaga])
    async def vagas(
        request: Request,
        limite: int = Query(20, ge=1, le=100),
        busca: str | None = Query(None, max_length=100),
    ) -> list[Vaga]:
        return await listar_vagas(request.app.state.pool, limite, busca)

    return app


app = create_app()
