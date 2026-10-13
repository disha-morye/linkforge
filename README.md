# LinkForge — URL shortener with click analytics

Domain: Backend / SaaS | Stack: Python, FastAPI, PostgreSQL, Docker

## Milestones

- M1: project scaffold (repo layout, venv/uv, config, CI stub), README with ASCII architecture
- M2: core shorten API (POST /shorten, GET /{code} redirect, unique codes, 404 handling)
- M3: click tracking (record ip geo, user-agent, referrer, timestamp; migration + indexes)
- M4: analytics API (GET /{code}/stats, daily aggregate endpoint, JSON + CSV export)
- M5: link management (delete, expiry, password protect, rate limiting middleware)
- M6: test suite to green (pytest, API + unit), coverage badge
- M7: Docker + docker-compose (app + postgres), local dev docs
- M8: README polish, API reference, LICENSE, tag v1.0.0

**Status:** M3 in progress — click tracking recording implemented.

## ASCII Architecture

```text
┌─────────────────────────┐
│  LinkForge URL Shortener │
│  • API: POST /shorten    │
│  • Redirect: GET /{code} │
│  • Analytics: GET /{code}/stats │
└─────────────────────────┘
```

## Installation

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Docker Usage

```bash
docker compose build
docker compose up -d
```

The app will be available at http://localhost:8000
The PostgreSQL database is available on port 5432 locally.

## Usage

```bash
# Start the server
uvicorn app:app --reload

# Shorten a URL
curl -X POST http://localhost:8000/shorten \
  -d '{"url": "https://example.com"}' \
  -H 'Content-Type: application/json'

# Redirect (records a click)
curl http://localhost:8000/abc123
```

## Usage API

```bash
# Start the server
uvicorn app:app --reload

# Shorten a URL
curl -X POST http://localhost:8000/shorten \
  -d '{"url": "https://example.com"}' \
  -H 'Content-Type: application/json'

# Redirect (records a click)
curl http://localhost:8000/abc123
```

## Click Tracking

The redirect endpoint records clicks with IP, User-Agent, and timestamp. See M3 for details.

## License

MIT
# M5: link management stub (delete /{code}, expiry placeholder, rate-limit middleware)
