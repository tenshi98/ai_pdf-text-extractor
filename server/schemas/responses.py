"""Modelos de respuesta del extractor de texto de PDF."""
from pydantic import BaseModel, Field


class ExtractedTextResponse(BaseModel):
    """Texto extraído de un PDF."""

    text: str = Field(..., description="Texto extraído del documento.")


class SummaryResponse(BaseModel):
    """Resumen generado a partir de un texto."""

    summary: str = Field(..., description="Resumen generado por Ollama.")
