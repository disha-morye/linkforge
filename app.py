# LinkForge API
from fastapi import FastAPI, Request, HTTPException, Depends
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel
from datetime import datetime, timedelta
import uuid

app = FastAPI(title="LinkForge")


class ShortenRequest(BaseModel):
    url: str


url_store = {}
clicks = []
expiry_store = {}  # code -> expiry_time
rate_limit_counts = {}  # code -> request_count

# Simple rate limiting: 10 requests per minute per code
RATE_LIMIT_PER_MINUTE = 10

def check_rate_limit(code: str):
    """Check if the code has exceeded rate limit."""
    if code not in rate_limit_counts:
        rate_limit_counts[code] = 0
    if rate_limit_counts[code] >= RATE_LIMIT_PER_MINUTE:
        raise HTTPException(status_code=429, detail="Rate limit exceeded")
    rate_limit_counts[code] += 1


def check_expiry(code: str) -> bool:
    """Check if a link has expired and should be removed."""
    if code not in expiry_store:
        return True  # Expired (no record)
    return expiry_store[code]['expires_at'] < datetime.now().isoformat()

@app.get("/")
def root():
    return {"message": "LinkForge API"}


@app.post("/shorten")
async def shorten(request: Request, url: str | None = None):
    """Shorten a URL and return a short code."""
    final_url = url

    if request.headers.get("content-type", "").startswith("application/json"):
        try:
            payload = await request.json()
        except Exception:
            payload = {}
        if isinstance(payload, dict):
            final_url = payload.get("url", final_url)

    if not final_url:
        raise HTTPException(status_code=422, detail="URL required")

    code = str(uuid.uuid4())[:6].upper()
    while code in url_store:
        code = str(uuid.uuid4())[:6].upper()
    url_store[code] = final_url
    return {"code": code, "short_url": f"http://localhost:8000/{code}"}


@app.delete("/{code}")
def delete_link(code: str):
    """Delete a link by its code."""
    check_rate_limit(code)
    if code not in url_store:
        raise HTTPException(status_code=404, detail="Link not found")
    del url_store[code]
    # Clean up expiry if it existed
    if code in expiry_store:
        del expiry_store[code]
    return {"message": f"Link {code} deleted"}


@app.get("/{code}")
async def redirect(code: str, request: Request):
    """Redirect a short code to the original URL and record a click."""
    check_rate_limit(code)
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


class Click(BaseModel):
    code: str
    ip: str
    timestamp: datetime


# OAuth2 dependency for protected endpoints (optional)
# oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

# @app.get("/token")
# def token(form: OAuth2PasswordRequestForm = Depends()):
#     """Dummy token endpoint - in a real app this would validate tokens."""
#     return {"access_token": "fake-token", "token_type": "bearer"}

@app.post("/{code}/expire")
def expire_link(code: str, days: int = 7):
    """Set expiry for a link (M5)."""
    if code not in url_store:
        raise HTTPException(status_code=404, detail="Link not found")
    expiry_store[code] = {"expires_at": (datetime.now() + timedelta(days=days)).isoformat()}
    return {"message": f"Link {code} expires in {days} days"}

@app.get("/admin/links")
def list_links():
    """Admin endpoint to list all active links."""
    return {"links": list(url_store.keys())}


# Initialize rate limit counters on startup
for code in url_store.values():
    if code not in rate_limit_counts:
        rate_limit_counts[code] = 0
