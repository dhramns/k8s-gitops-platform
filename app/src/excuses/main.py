"""DevOps Excuses API: a small service used to demonstrate a production-grade
Kubernetes delivery path (container, Helm, probes, metrics, GitOps)."""

from __future__ import annotations

import logging
import os
import random

from fastapi import FastAPI, HTTPException, Query
from prometheus_client import Counter, make_asgi_app
from pydantic import BaseModel

from excuses import __version__
from excuses.data import EXCUSES

logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO"), format='{"level":"%(levelname)s","msg":"%(message)s"}')
log = logging.getLogger("excuses")

ENVIRONMENT = os.getenv("APP_ENV", "local")

SERVED = Counter("excuses_served_total", "Excuses handed out", ["category"])

app = FastAPI(title="DevOps Excuses API", version=__version__)
app.mount("/metrics", make_asgi_app())
log.info("starting excuses %s in %s", __version__, ENVIRONMENT)

_ALL: list[tuple[int, str, str]] = [
    (i, category, text) for i, (category, text) in enumerate((c, t) for c, ts in EXCUSES.items() for t in ts)
]


class Excuse(BaseModel):
    id: int
    category: str
    text: str


def _to_model(row: tuple[int, str, str]) -> Excuse:
    return Excuse(id=row[0], category=row[1], text=row[2])


@app.get("/healthz", include_in_schema=False)
def healthz() -> dict:
    """Liveness: the process is up and serving."""
    return {"status": "ok"}


@app.get("/readyz", include_in_schema=False)
def readyz() -> dict:
    """Readiness: the data needed to serve traffic is loaded."""
    if not _ALL:
        raise HTTPException(status_code=503, detail="no excuses loaded")
    return {"status": "ready", "excuses": len(_ALL)}


@app.get("/api/info")
def info() -> dict:
    return {"version": __version__, "environment": ENVIRONMENT, "pod": os.getenv("HOSTNAME", "unknown")}


@app.get("/api/categories")
def categories() -> list[str]:
    return sorted(EXCUSES)


@app.get("/api/excuse", response_model=Excuse)
def random_excuse(category: str | None = Query(default=None, description="Limit to one category")) -> Excuse:
    pool = [r for r in _ALL if category is None or r[1] == category]
    if not pool:
        raise HTTPException(status_code=404, detail=f"unknown category '{category}'")
    row = random.choice(pool)  # noqa: S311 - not security sensitive
    SERVED.labels(category=row[1]).inc()
    return _to_model(row)


@app.get("/api/excuses", response_model=list[Excuse])
def list_excuses(category: str | None = None) -> list[Excuse]:
    return [_to_model(r) for r in _ALL if category is None or r[1] == category]


@app.get("/api/excuses/{excuse_id}", response_model=Excuse)
def get_excuse(excuse_id: int) -> Excuse:
    if not 0 <= excuse_id < len(_ALL):
        raise HTTPException(status_code=404, detail="no such excuse")
    return _to_model(_ALL[excuse_id])
