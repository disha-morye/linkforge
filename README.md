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

Status: M1 started.
