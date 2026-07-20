"""
models.py — Pydantic schemas para validación de datos del cuestionario.
Cada campo q1-q16 acepta únicamente enteros entre 1 y 5 (escala Likert).
"""
from pydantic import BaseModel, Field


class SurveyResponse(BaseModel):
    """Payload de respuesta completa del cuestionario (16 preguntas)."""

    q1:  int = Field(..., ge=1, le=5, description="Pregunta 1 — valor Likert 1-5")
    q2:  int = Field(..., ge=1, le=5, description="Pregunta 2 — valor Likert 1-5")
    q3:  int = Field(..., ge=1, le=5, description="Pregunta 3 — valor Likert 1-5")
    q4:  int = Field(..., ge=1, le=5, description="Pregunta 4 — valor Likert 1-5")
    q5:  int = Field(..., ge=1, le=5, description="Pregunta 5 — valor Likert 1-5")
    q6:  int = Field(..., ge=1, le=5, description="Pregunta 6 — valor Likert 1-5")
    q7:  int = Field(..., ge=1, le=5, description="Pregunta 7 — valor Likert 1-5")
    q8:  int = Field(..., ge=1, le=5, description="Pregunta 8 — valor Likert 1-5")
    q9:  int = Field(..., ge=1, le=5, description="Pregunta 9 — valor Likert 1-5")
    q10: int = Field(..., ge=1, le=5, description="Pregunta 10 — valor Likert 1-5")
    q11: int = Field(..., ge=1, le=5, description="Pregunta 11 — valor Likert 1-5")
    q12: int = Field(..., ge=1, le=5, description="Pregunta 12 — valor Likert 1-5")
    q13: int = Field(..., ge=1, le=5, description="Pregunta 13 — valor Likert 1-5")
    q14: int = Field(..., ge=1, le=5, description="Pregunta 14 — valor Likert 1-5")
    q15: int = Field(..., ge=1, le=5, description="Pregunta 15 — valor Likert 1-5")
    q16: int = Field(..., ge=1, le=5, description="Pregunta 16 — valor Likert 1-5")

    model_config = {
        "json_schema_extra": {
            "example": {
                "q1": 5, "q2": 4, "q3": 5, "q4": 3,
                "q5": 2, "q6": 3, "q7": 1, "q8": 2,
                "q9": 4, "q10": 3, "q11": 4, "q12": 5,
                "q13": 2, "q14": 3, "q15": 2, "q16": 1,
            }
        }
    }
