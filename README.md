# LinkForge — URL shortener with click analytics

Domain: Backend / SaaS | Stack: Python, FastAPI, PostgreSQL, Docker

## Milestones

- M1: project scaffold (repo layout, venv/uv, config, CI stub), README with ASCII architecture ✅
- M2: core shorten API ✅
- M3: click tracking ✅
- M4: analytics API ✅
- M5: link management ✅
- M6: test suite to green ✅
- M7: Docker + docker-compose ✅
- M8: README polish, API reference, LICENSE, tag v1.0.0 ✅

**Status:** M8 complete — v1.0.0 released.

## Architecture

```text
LinkForge URL Shortener
• API: POST /shorten
• Redirect: GET /{code}
• Analytics: GET /{code}/stats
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

App at `http://localhost:8000`. PostgreSQL on port 5432.

## Usage

```bash
uvicorn app:app --reload
curl -X POST http://localhost:8000/shorten -H 'Content-Type: application/json' -d '{"url":"https://example.com"}'
```

## API Reference

- `GET /` — health
- `POST /shorten` — create link
- `GET /{code}` — redirect + record click
- `GET /{code}/stats` — click analytics
- `GET /stats` — daily aggregate
- `POST /{code}/expire` — set expiry
- `GET /admin/links` — list links
- `DELETE /{code}` — delete link

FastAPI interactive docs: `/docs`.

## License

MIT
