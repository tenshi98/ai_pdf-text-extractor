"""Dependencias reutilizables para inyección en las rutas HTTP."""
from typing import Annotated

from fastapi import Depends

from server.config import Settings, get_settings
from server.services.ollama import OllamaClient
from server.services.pdf_tools import PdfService

SettingsDep = Annotated[Settings, Depends(get_settings)]
"""Alias de tipo para inyectar la configuración del servicio."""


def get_ollama_client(settings: SettingsDep) -> OllamaClient:
    """Construye un cliente de Ollama con la configuración actual."""
    return OllamaClient(settings)


OllamaClientDep = Annotated[OllamaClient, Depends(get_ollama_client)]
"""Alias de tipo para inyectar el cliente de Ollama en una ruta."""


def get_pdf_service(client: OllamaClientDep) -> PdfService:
    """Construye el servicio de PDF con el cliente inyectado."""
    return PdfService(client)


PdfServiceDep = Annotated[PdfService, Depends(get_pdf_service)]
"""Alias de tipo para inyectar el servicio de PDF en una ruta."""
