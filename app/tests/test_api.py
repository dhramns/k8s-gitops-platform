from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from excuses.data import EXCUSES
from excuses.main import app

client = TestClient(app)
TOTAL = sum(len(v) for v in EXCUSES.values())


def test_liveness_and_readiness():
    assert client.get("/healthz").json() == {"status": "ok"}
    ready = client.get("/readyz")
    assert ready.status_code == 200
    assert ready.json()["excuses"] == TOTAL


def test_random_excuse_shape():
    body = client.get("/api/excuse").json()

    assert set(body) == {"id", "category", "text"}
    assert body["category"] in EXCUSES


@pytest.mark.parametrize("category", sorted(EXCUSES))
def test_random_excuse_respects_category(category):
    for _ in range(5):
        assert client.get("/api/excuse", params={"category": category}).json()["category"] == category


def test_unknown_category_is_404():
    assert client.get("/api/excuse", params={"category": "blockchain"}).status_code == 404


def test_list_and_get_by_id():
    all_excuses = client.get("/api/excuses").json()
    assert len(all_excuses) == TOTAL

    first = all_excuses[0]
    assert client.get(f"/api/excuses/{first['id']}").json() == first
    assert client.get(f"/api/excuses/{TOTAL}").status_code == 404


def test_categories_sorted():
    assert client.get("/api/categories").json() == sorted(EXCUSES)


def test_metrics_count_served_excuses():
    client.get("/api/excuse", params={"category": "dns"})

    metrics = client.get("/metrics/").text
    assert 'excuses_served_total{category="dns"}' in metrics


def test_info_reports_version_and_environment():
    body = client.get("/api/info").json()

    assert body["version"] == "1.0.0"
    assert "environment" in body
