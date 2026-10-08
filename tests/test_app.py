import pytest
from datetime import datetime
from fastapi.testclient import TestClient
from app import app, url_store, clicks


@pytest.fixture(autouse=True)
def reset_state():
    url_store.clear()
    clicks.clear()
    yield


@pytest.fixture
def client():
    return TestClient(app)


def test_root(client):
    resp = client.get("/")
    assert resp.status_code == 200
    assert resp.json()["message"] == "LinkForge API"


def test_shorten(client):
    resp = client.post("/shorten", json={"url": "https://example.com"})
    assert resp.status_code == 200
    data = resp.json()
    assert "code" in data
    assert len(data["code"]) == 6
    assert data["code"] in url_store
    assert data["short_url"].endswith(f"/{data['code']}")


def test_shorten_uniqueness(client):
    for _ in range(10):
        client.post("/shorten", json={"url": "https://example.com"})
    assert len(url_store) == 10


def test_redirect_404(client):
    resp = client.get("/notfound")
    assert resp.status_code == 404
    assert resp.json()["detail"] == "URL not found"


def test_redirect_succeeds(client):
    client.post("/shorten", json={"url": "https://example.com"})
    code = list(url_store.keys())[0]
    resp = client.get(f"/{code}")
    assert resp.status_code == 200
    assert resp.json()["original_url"] == "https://example.com"


def test_redirect_records_click(client):
    client.post("/shorten", json={"url": "https://example.com"})
    code = list(url_store.keys())[0]
    client.get(f"/{code}", headers={"User-Agent": "TestAgent"})
    assert len(clicks) == 1
    click = clicks[0]
    assert click.code == code
    assert click.ip == "testclient"
    assert isinstance(click.timestamp, datetime)
