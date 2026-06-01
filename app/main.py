from fastapi import FastAPI
from fastapi.responses import HTMLResponse

from app.api.v1.router import router as v1_router


app = FastAPI(title="MosPolyFormula API", version="0.1.0")
app.include_router(v1_router)


@app.get("/", response_class=HTMLResponse)
def index():
    with open("app/static/index.html", encoding="utf-8") as f:
        return f.read()


@app.get("/health")
def health():
    return {"status": "ok"}
