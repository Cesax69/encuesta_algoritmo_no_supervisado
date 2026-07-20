"""
main.py — Punto de entrada de la aplicación FastAPI.

Sirve:
  - Los archivos estáticos del frontend en /assets/*
  - La SPA (index.html) en GET /
  - Los endpoints REST en /api/*
"""
import os
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from database import init_db, save_response, get_all_responses
from models import SurveyResponse

# ── Configuración de la app ────────────────────────────────────────────────────

app = FastAPI(
    title="Survey API — Análisis No Supervisado",
    description="API para recolectar respuestas de cuestionario Likert de 16 preguntas.",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
)

# ── CORS ───────────────────────────────────────────────────────────────────────
# En producción, reemplaza "*" con la URL de tu app en Railway.
_cors_env = os.getenv("CORS_ORIGINS", "*")
_cors_origins = _cors_env.split(",") if _cors_env != "*" else ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=_cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)

# ── Startup ────────────────────────────────────────────────────────────────────

@app.on_event("startup")
async def on_startup() -> None:
    """Crea la tabla responses en PostgreSQL si no existe."""
    init_db()
    print("✅ Base de datos inicializada correctamente.")

# ── API Routes ─────────────────────────────────────────────────────────────────

@app.get("/api/health", tags=["Infraestructura"])
def health_check():
    """Health check para Railway y monitoreo externo."""
    return {"status": "ok", "service": "survey-api", "version": "1.0.0"}


@app.post("/api/responses", status_code=201, tags=["Cuestionario"])
def create_response(data: SurveyResponse):
    """
    Guarda una respuesta completa del cuestionario.
    Todos los campos q1-q16 son requeridos con valores entre 1 y 5.
    """
    try:
        response_id = save_response(data)
        return {
            "success": True,
            "message": "Respuesta guardada exitosamente.",
            "id": response_id,
        }
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Error al guardar en la base de datos: {exc}",
        )


@app.get("/api/responses", tags=["Cuestionario"])
def list_responses():
    """
    Devuelve todas las respuestas recolectadas (para análisis ML).
    Considera proteger este endpoint con una API key en producción.
    """
    try:
        return get_all_responses()
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))

# ── Archivos estáticos del frontend ───────────────────────────────────────────

_frontend_dir = Path(__file__).parent / "frontend"

if _frontend_dir.exists():
    # Sirve CSS, JS e imágenes desde /assets/
    app.mount("/assets", StaticFiles(directory=str(_frontend_dir)), name="assets")
else:
    print("⚠️  Directorio frontend/ no encontrado. El servidor API sigue funcionando.")


@app.get("/", include_in_schema=False)
def serve_index():
    """Sirve el frontend SPA."""
    index_path = _frontend_dir / "index.html"
    if not index_path.exists():
        return {"message": "API activa. El frontend no está disponible en este entorno."}
    return FileResponse(str(index_path))


@app.get("/{full_path:path}", include_in_schema=False)
def serve_spa(full_path: str):
    """Catch-all para rutas del SPA — devuelve index.html."""
    file_path = _frontend_dir / full_path
    if file_path.exists() and file_path.is_file():
        return FileResponse(str(file_path))
    index_path = _frontend_dir / "index.html"
    if index_path.exists():
        return FileResponse(str(index_path))
    raise HTTPException(status_code=404, detail="Recurso no encontrado.")
