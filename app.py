# LinkForge API
from fastapi import FastAPI
app = FastAPI(title="LinkForge")

@app.get("/")
def root():
    return {"message": "LinkForge API"}
