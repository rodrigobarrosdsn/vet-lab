import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from main.config import initialize, settings, shutdown
from main.routes import router

logging.basicConfig()
logging.root.setLevel(logging.INFO)

if settings.ENABLE_TRACE_SQL:
    logging.getLogger("sqlalchemy.engine").setLevel(logging.INFO)


async def _startup_event() -> None:
    await initialize()


async def _shutdown_event() -> None:
    logging.info("Shutting down...")
    await shutdown()
    logging.info("Shutdown complete.")


@asynccontextmanager
async def _lifespan(app: FastAPI) -> AsyncIterator[None]:
    await _startup_event()
    yield
    await _shutdown_event()


app = FastAPI(
    title="vet-lab",
    summary="A veterinary clinic system built as a study lab.",
    lifespan=_lifespan,
)

app.include_router(router)
