"""Pruebas de integración del extractor de texto de PDF."""
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from server.application import app
from server.dependencies import get_ollama_client, get_pdf_service
from server.services.ollama import OllamaRequestError


class FakeOllamaClient:
    """Doble del cliente de Ollama con respuesta o error configurables."""

    def __init__(self, reply: str = "texto simulado", error: Exception | None = None) -> None:
        self._reply = reply
        self._error = error

    def generate(self, prompt: str, fallback: str) -> str:
        if self._error is not None:
            raise self._error
        return self._reply


class FakePdfService:
    """Doble del servicio de PDF para comprobar el enrutado del OCR."""

    def extract_text(self, pdf_bytes: bytes) -> str:
        return "texto normal"

    def extract_text_with_ocr(self, pdf_bytes: bytes) -> str:
        return "texto ocr"

    def summarize(self, text: str) -> str:
        return "resumen simulado"


@pytest.fixture(autouse=True)
def _clear_dependency_overrides():
    yield
    app.dependency_overrides.clear()


def build_client(ollama: FakeOllamaClient) -> TestClient:
    app.dependency_overrides[get_ollama_client] = lambda: ollama
    return TestClient(app)


def test_homepage_returns_html() -> None:
    with build_client(FakeOllamaClient()) as client:
        response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]


def test_static_assets_are_served() -> None:
    with build_client(FakeOllamaClient()) as client:
        assert client.get("/static/style.css").status_code == 200
        assert client.get("/static/script.js").status_code == 200


def test_extract_text_from_ejemplo_extractor_pdf() -> None:
    try:
        import pymupdf as fitz  # noqa: F401
    except ImportError:
        pytest.importorskip("fitz")
    pdf_path = Path(__file__).resolve().parents[1] / "ejemplo_extractor_pdf.pdf"
    with build_client(FakeOllamaClient()) as client:
        response = client.post(
            "/extract_text/",
            files={
                "file": (
                    "ejemplo_extractor_pdf.pdf",
                    pdf_path.read_bytes(),
                    "application/pdf",
                )
            },
        )
    assert response.status_code == 200
    assert response.json()["text"].strip()


def test_extract_text_uses_ocr_when_requested() -> None:
    app.dependency_overrides[get_pdf_service] = lambda: FakePdfService()
    with TestClient(app) as client:
        response = client.post(
            "/extract_text/",
            files={
                "file": ("ejemplo_extractor_pdf.pdf", b"%PDF-1.4", "application/pdf")
            },
            data={"ocr": "true"},
        )
    assert response.status_code == 200
    assert response.json() == {"text": "texto ocr"}


def test_extract_text_rejects_non_pdf() -> None:
    with build_client(FakeOllamaClient()) as client:
        response = client.post(
            "/extract_text/",
            files={"file": ("notes.txt", b"hello", "text/plain")},
        )
    assert response.status_code == 400


def test_extract_text_requires_file() -> None:
    with build_client(FakeOllamaClient()) as client:
        response = client.post("/extract_text/", data={})
    assert response.status_code == 422


def test_summarize_returns_generated_text() -> None:
    with build_client(FakeOllamaClient()) as client:
        response = client.post("/summarize/", data={"text": "Texto largo de prueba."})
    assert response.status_code == 200
    assert response.json() == {"summary": "texto simulado"}


def test_summarize_handles_ollama_failure() -> None:
    error = OllamaRequestError("conexión rechazada")
    with build_client(FakeOllamaClient(error=error)) as client:
        response = client.post("/summarize/", data={"text": "Texto largo de prueba."})
    assert response.status_code == 500
    assert "Request to Ollama failed" in response.json()["detail"]
