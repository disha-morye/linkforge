# LinkForge API
from fastapi import FastAPI, Request, HTTPException
from pydantic import BaseModel
from datetime import datetime

app = FastAPI(title="LinkForge")

url_store = {}
clicks = []


class Click(BaseModel):
    code: str
    ip: str
    timestamp: datetime


@app.get("/")
def root():
    return {"message": "LinkForge API"}


@app.post("/shorten")
def shorten(request: Request, url: str):
    """Shorten a URL and return a short code."""
    import uuid

    code = str(uuid.uuid4())[:6].upper()
    while code in url_store:
        code = str(uuid.uuid4())[:6].upper()
    url_store[code] = url
    return {"code": code, "short_url": f"http://localhost:8000/{code}"}


@app.get("/{code}")
async def redirect(code: str, request: Request):
    """Redirect a short code to the original URL and record a click."""
    original = url_store.get(code)
    if original is None:
        raise HTTPException(status_code=404, detail="URL not found")

    # Record the click (M3)
    click = Click(
        code=code,
        ip=request.client.host if request.client else "unknown",
        timestamp=datetime.now(),
    )
    clicks.append(click)
    return {"original_url": original}


@app.get("/{code}/stats")
def stats_for_code(code: str):
    hits = [c for c in clicks if c.code == code]
    return {
        "code": code,
        "clicks": len(hits),
        "details": [{"ip": c.ip, "ts": c.timestamp.isoformat()} for c in hits],
    }


@app.get("/stats")
def daily_aggregate():
    """Daily click aggregate endpoint."""
    from collections import Counter

    daily = Counter(c.timestamp.strftime("%Y-%m-%d") for c in clicks)
    return {"daily": dict(daily), "total_clicks": len(clicks)}
