"""Single-process ASGI serving with bounded inference concurrency."""

import os
from contextlib import asynccontextmanager
from threading import BoundedSemaphore
from typing import Annotated, Literal

from fastapi import FastAPI, HTTPException, Query, Request
from pydantic import BaseModel

from search.cli import MODES, UNDERSTANDING
from search.runtime import load_engine, read_config


class Hit(BaseModel):
    product_id: str
    title: str


class SearchResponse(BaseModel):
    results: list[Hit]


def create_app(engine_loader=load_engine):
    @asynccontextmanager
    async def lifespan(app):
        config = read_config(os.getenv("SEARCH_CONFIG", "configs/local.toml"))
        mode = os.getenv("SEARCH_MODE", "bm25")
        understanding = os.getenv("SEARCH_UNDERSTANDING", "raw")
        if mode not in MODES or understanding not in UNDERSTANDING:
            raise ValueError("Invalid service mode or query understanding setting")
        app.state.engine = engine_loader(config, (mode,))
        app.state.config = config
        app.state.mode = mode
        app.state.understanding = understanding
        app.state.slot = BoundedSemaphore()
        yield

    app = FastAPI(title="E-commerce Hybrid Search", lifespan=lifespan)

    @app.get("/healthz")
    def health() -> dict[str, Literal["ok"]]:
        return {"status": "ok"}

    @app.get("/readyz")
    def ready(request: Request):
        return {"status": "ready", "mode": request.app.state.mode}

    @app.get("/search", response_model=SearchResponse)
    def search(
        request: Request,
        q: Annotated[str, Query(min_length=1, max_length=256)],
        k: Annotated[int, Query(ge=1, le=100)] = 10,
    ):
        state = request.app.state
        config = state.config
        if not q.strip() or k > config.depth:
            raise HTTPException(422, "Query must contain text and k must fit the retrieval depth")
        if not state.slot.acquire(blocking=False):
            raise HTTPException(503, "Search is busy", headers={"Retry-After": "1"})
        try:
            ranking = state.engine.search(
                q,
                state.mode,
                state.understanding,
                k,
                config.depth,
                config.rerank_depth,
                config.rrf_constant,
            )
            return SearchResponse(
                results=[
                    Hit(product_id=pid, title=state.engine.products[pid].title)
                    for pid in ranking.results
                ]
            )
        finally:
            state.slot.release()

    return app


app = create_app()
