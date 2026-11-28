"""Lógica de dominio: extracción de texto de PDF, OCR y resumen."""
import tempfile
from pathlib import Path

from server.services.ollama import OllamaClient


class PdfProcessingError(Exception):
    """No se pudo procesar el PDF."""


class PdfService:
    """Servicio que extrae texto de PDF y lo resume con Ollama."""

    FALLBACK = "No summary available."

    def __init__(self, client: OllamaClient) -> None:
        """Guarda el cliente de Ollama inyectado.

        :param client: Cliente configurado para el modelo local.
        :type client: server.services.ollama.OllamaClient
        """
        self._client = client

    def extract_text(self, pdf_bytes: bytes) -> str:
        """Extrae el texto de un PDF con PyMuPDF.

        :param pdf_bytes: Contenido binario del PDF.
        :type pdf_bytes: bytes
        :returns: Texto extraído o un mensaje si el PDF no contiene texto.
        :rtype: str
        :raises PdfProcessingError: Si falta PyMuPDF o el PDF no se puede leer.
        """
        try:
            try:
                import pymupdf as fitz
            except ImportError:
                import fitz
        except ImportError as exc:
            raise PdfProcessingError(
                "PyMuPDF no está instalado. Ejecuta: pip install -r requirements.txt"
            ) from exc

        try:
            with fitz.open(stream=pdf_bytes, filetype="pdf") as document:
                text = "\n".join(page.get_text("text") for page in document)
        except Exception as exc:
            raise PdfProcessingError(f"No se pudo leer el PDF: {exc}") from exc

        return text if text.strip() else "No text found in the PDF."

    def extract_text_with_ocr(self, pdf_bytes: bytes) -> str:
        """Extrae texto de un PDF escaneado aplicando OCR.

        :param pdf_bytes: Contenido binario del PDF.
        :type pdf_bytes: bytes
        :returns: Texto reconocido por Tesseract.
        :rtype: str
        :raises PdfProcessingError: Si faltan las dependencias de OCR o falla
            el procesamiento.
        """
        try:
            from pdf2image import convert_from_path
            import pytesseract
        except ImportError as exc:
            raise PdfProcessingError(
                "El OCR requiere pdf2image, pytesseract y Pillow. Ejecuta: "
                "pip install -r requirements-optional.txt"
            ) from exc

        temp_path = None
        try:
            with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as temp_file:
                temp_file.write(pdf_bytes)
                temp_path = Path(temp_file.name)

            images = convert_from_path(str(temp_path))
            text = "\n".join(pytesseract.image_to_string(image) for image in images)
        except Exception as exc:
            raise PdfProcessingError(f"No se pudo aplicar OCR al PDF: {exc}") from exc
        finally:
            if temp_path is not None:
                temp_path.unlink(missing_ok=True)

        return text if text.strip() else "No text found in the PDF."

    def summarize(self, text: str) -> str:
        """Resume el texto de un documento con Ollama.

        :param text: Texto a resumir.
        :type text: str
        :returns: Resumen generado por el modelo.
        :rtype: str
        """
        full_prompt = f"Summarize the following document text:\n\n{text}"
        return self._client.generate(full_prompt, self.FALLBACK)
