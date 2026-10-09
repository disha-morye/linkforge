import pytest
from datetime import datetime
from fastapi.testclient import TestClient
from app import app, url_store, clicks, expiry_store, rate_limit_counts
from datetime import datetime, timedelta


@pytest.fixture(autouse=True)
def reset_state():
    url_store.clear()
    clicks.clear()
    expiry_store.clear()
    rate_limit_counts.clear()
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


def test_delete_link(client):
    # Create a link first
    client.post("/shorten", json={"url": "https://example.com"})
    code = list(url_store.keys())[0]

    # Delete the link
    resp = client.delete(f"/{code}")
    assert resp.status_code == 200
    assert resp.json()["message"] == f"Link {code} deleted"
    assert code not in url_store

    # Try to redirect deleted link - should fail
    resp = client.get(f"/{code}")
    assert resp.status_code == 404


def test_rate_limit(client):
    # Create a link
    client.post("/shorten", json={"url": "https://example.com"})
    code = list(url_store.keys())[0]

    # Make requests up to rate limit
    for _ in range(10):  # RATE_LIMIT_PER_MINUTE = 10
        resp = client.get(f"/{code}")
        assert resp.status_code == 200

    # Next request should fail with rate limit
    resp = client.get(f"/{code}")
    assert resp.status_code == 429
    assert resp.json()["detail"] == "Rate limit exceeded"


def test_admin_list_links(client):
    client.post("/shorten", json={"url": "https://example.com"})
    client.post("/shorten", json={"url": "https://example.org"})
    
    resp = client.get("/admin/links")
    assert resp.status_code == 200
    data = resp.json()
    assert "links" in data
    assert len(data["links"]) == 2
