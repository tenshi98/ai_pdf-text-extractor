"""Rutas HTTP del extractor de texto de PDF.

Expone la página de inicio, la extracción de texto (con OCR opcional) y el
resumen de documentos. La lógica se delega en
:class:`server.services.pdf_tools.PdfService`.
"""
import logging
from typing import Annotated

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse

from server.config import get_settings
from server.dependencies import PdfServiceDep, SettingsDep
from server.schemas.responses import ExtractedTextResponse, SummaryResponse
from server.services.ollama import OllamaRequestError, OllamaResponseError
from server.services.pdf_tools import PdfProcessingError

logger = logging.getLogger(__name__)

router = APIRouter()
"""Enrutador con los endpoints públicos del servicio."""


@router.get("/", response_class=FileResponse, summary="Sirve la interfaz web")
def serve_homepage() -> FileResponse:
    """Devuelve el archivo ``static/index.html``."""
    settings = get_settings()
    return FileResponse(settings.static_dir / "index.html")


@router.post(
    "/extract_text/",
    response_model=ExtractedTextResponse,
    summary="Extrae el texto de un PDF",
)
async def extract_text(
    service: PdfServiceDep,
    settings: SettingsDep,
    file: Annotated[UploadFile, File(description="Archivo PDF.")],
    ocr: Annotated[bool, Form(description="Aplicar OCR a PDF escaneados.")] = False,
) -> ExtractedTextResponse:
    """Extrae el texto del PDF subido.

    :raises fastapi.HTTPException: ``400`` si el archivo no es PDF; ``413``
        si supera el límite; ``500`` si falla la extracción.
    """
    filename = file.filename or ""
    if not filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    pdf_bytes = await file.read()
    limit = settings.max_pdf_mb * 1024 * 1024
    if len(pdf_bytes) > limit:
        raise HTTPException(
            status_code=413,
            detail=f"PDF file exceeds the {settings.max_pdf_mb} MB limit.",
        )

    try:
        text = service.extract_text_with_ocr(pdf_bytes) if ocr else service.extract_text(pdf_bytes)
    except PdfProcessingError as exc:
        logger.error("Fallo al procesar el PDF: %s", exc)
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    return ExtractedTextResponse(text=text)


@router.post("/summarize/", response_model=SummaryResponse, summary="Resume un texto")
def summarize(
    service: PdfServiceDep,
    text: Annotated[str, Form(description="Texto que se resumirá.")],
) -> SummaryResponse:
    """Resume el texto indicado con Ollama.

    :raises fastapi.HTTPException: ``500`` si la comunicación con Ollama falla.
    """
    try:
        summary = service.summarize(text)
    except OllamaRequestError as exc:
        logger.error("Fallo al contactar con Ollama: %s", exc)
        raise HTTPException(
            status_code=500,
            detail=f"Request to Ollama failed: {exc}",
        ) from exc
    except OllamaResponseError as exc:
        logger.error("Respuesta inválida de Ollama: %s", exc)
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    return SummaryResponse(summary=summary)
