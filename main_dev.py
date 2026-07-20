"""
main_dev.py — Versión de desarrollo local con SQLite.
Usa este archivo para probar sin PostgreSQL:
    uvicorn main_dev:app --reload

Para producción en Railway, usa main.py (con PostgreSQL).
"""
import os
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

# Importa el módulo SQLite en lugar del PostgreSQL
from database_sqlite import init_db, save_response, get_all_responses
from models import SurveyResponse

app = FastAPI(
    title="Survey API — Desarrollo Local (SQLite)",
    version="1.0.0-dev",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def on_startup() -> None:
    init_db()
    print("[OK] SQLite listo para desarrollo local.")
    print("[>>] Cuestionario en: http://localhost:8000")
    print("[>>] API docs en:     http://localhost:8000/api/docs")
    print("[>>] Datos en:        http://localhost:8000/api/responses")

# ── Endpoints ─────────────────────────────────────────────────────

@app.get("/api/health", tags=["Infraestructura"])
def health():
    return {"status": "ok", "db": "sqlite", "env": "development"}

@app.post("/api/responses", status_code=201, tags=["Cuestionario"])
def create_response(data: SurveyResponse):
    try:
        rid = save_response(data)
        return {"success": True, "message": "Respuesta guardada.", "id": rid}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))

@app.get("/api/responses", tags=["Cuestionario"])
def list_responses():
    try:
        return get_all_responses()
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))

# ── Frontend estático ──────────────────────────────────────────────

_frontend = Path(__file__).parent / "frontend"
app.mount("/assets", StaticFiles(directory=str(_frontend)), name="assets")

@app.get("/", include_in_schema=False)
def index():
    return FileResponse(str(_frontend / "index.html"))

@app.get("/{path:path}", include_in_schema=False)
def spa(path: str):
    f = _frontend / path
    if f.exists() and f.is_file():
        return FileResponse(str(f))
    return FileResponse(str(_frontend / "index.html"))
