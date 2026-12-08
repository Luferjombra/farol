import asyncio
import contextlib
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from farol.api.routes import router
from farol.config import get_settings
from farol.db import create_pool

log = logging.getLogger("farol.api")


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    app.state.pool = create_pool(settings.database_url)
    await app.state.pool.open()
    worker = None
    if settings.run_worker:
        from farol.tasks import app as tasks_app

        await tasks_app.open_async()
        worker = asyncio.create_task(tasks_app.run_worker_async(install_signal_handlers=False))
        log.info("queue worker running inside the API process")
    try:
        yield
    finally:
        if worker:
            worker.cancel()
            with contextlib.suppress(asyncio.CancelledError):
                await worker
            await tasks_app.close_async()
        await app.state.pool.close()


def create_app(*, with_lifespan: bool = True) -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="Farol API",
        version="0.1.0",
        description="AI career copilot. Job data from Remotive and Greenhouse public APIs.",
        lifespan=lifespan if with_lifespan else None,
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[o.strip() for o in settings.cors_origins.split(",") if o.strip()],
        allow_methods=["GET"],
        allow_headers=["X-API-Key"],
    )

    @app.get("/health", tags=["ops"])
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    app.include_router(router)
    return app


app = create_app()
