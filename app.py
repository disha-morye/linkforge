# LinkForge API
from fastapi import FastAPI
app = FastAPI(title="LinkForge")

@app.get("/")
def root():
    return {"message": "LinkForge API"}

# In-memory URL store
url_store = {}

# Shorten API
@app.post("/shorten")
def shorten(url: str):
    """Shorten a URL and return a short code."""
    import uuid
    code = str(uuid.uuid4())[:6].upper()
    while code in url_store:
        code = str(uuid.uuid4())[:6].upper()
    url_store[code] = url
    return {"code": code, "short_url": f"http://localhost:8000/{code}"}

# Redirect endpoint
@app.get("/{code}")
def redirect(code: str):
    """Redirect a short code to the original URL."""
    original = url_store.get(code)
    if original is None:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="URL not found")
    return {"original_url": original}

# M3: click tracking stub
from pydantic import BaseModel
from datetime import datetime
class Click(BaseModel):
    code: str
    ip: str
    timestamp: datetime
clicks = []
