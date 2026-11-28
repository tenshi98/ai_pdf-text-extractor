# Extractor de Texto de PDF con IA local (DeepSeek)

Extractor de texto de PDF asistido por IA local (DeepSeek).

Aplicación web construida con **FastAPI** que se comunica con un modelo local
servido por [Ollama](https://ollama.com/). El backend expone una API REST
documentada y el frontend es HTML, CSS y JavaScript sin frameworks.

---

## Tabla de Contenidos

- [Tecnologías utilizadas](#tecnologías-utilizadas)
- [Características](#características)
- [Requisitos](#requisitos)
- [Instalación](#instalación)
- [Configuración](#configuración)
- [Cómo ejecutar el proyecto](#cómo-ejecutar-el-proyecto)
- [Ejemplos de uso](#ejemplos-de-uso)
- [Estructura de carpetas completa del proyecto (backend + frontend)](#estructura-de-carpetas-completa-del-proyecto-backend--frontend)
- [Explicaciones breves de cada módulo](#explicaciones-breves-de-cada-módulo)
- [Solución de Problemas](#solución-de-problemas)
- [Notas Adicionales](#notas-adicionales)

---

## Tecnologías utilizadas

| Tecnología | Uso en el proyecto |
|---|---|
| Python 3.10+ | Lenguaje del backend. |
| FastAPI | Framework HTTP, validación e inyección de dependencias. |
| Uvicorn | Servidor ASGI para ejecutar la aplicación. |
| Pydantic v2 | Esquemas de respuesta y validación de datos. |
| pydantic-settings | Lectura de configuración desde el entorno y `.env`. |
| Requests | Cliente HTTP hacia Ollama y servicios externos. |
| python-multipart | Procesamiento de formularios `multipart/form-data`. |
| Ollama | Ejecución local del modelo `deepseek-r1`. |
| HTML5, CSS3 y JavaScript | Interfaz sin frameworks ni compilación. |
| pytest + httpx | Pruebas automatizadas y cliente de pruebas. |
| PyMuPDF | Extracción del texto de archivos PDF. |
| Tesseract + pdf2image (opcional) | OCR de documentos escaneados. |

## Características

- Extrae el texto de un PDF con PyMuPDF.
- Aplica OCR opcional a PDF escaneados con Tesseract.
- Resume el texto extraído con el modelo local.
- Interfaz web servida por el propio backend, sin frameworks de frontend.
- Documentación interactiva de la API en `/docs` y `/redoc`.
- Pruebas automatizadas con servicios simulados (no requieren red).
- Interfaz web servida por el propio backend, sin frameworks de frontend.
- Documentación interactiva de la API en `/docs` y `/redoc`.
- Configuración por variables de entorno o archivo `.env`.
- Registro de eventos con el módulo `logging` de Python.
- Pruebas automatizadas con servicios simulados (no requieren red).

## Requisitos

- Python **3.10 o superior**.
- [Ollama](https://ollama.com/download) instalado y en ejecución.
- Modelo `deepseek-r1` descargado (`ollama pull deepseek-r1`).
- Navegador moderno con soporte para `fetch` y `FormData`.
- `python-multipart` (se instala con `requirements.txt`).
- `PyMuPDF` (se instala con `requirements.txt`).
- Opcional: `pdf2image`, `pytesseract` y `Pillow` para OCR.
- Opcional: `curl` para probar la API desde la terminal.

## Instalación

```bash
cd "pdf-text-extractor"
python3 -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install --upgrade pip
pip install -r requirements.txt
pip install -r requirements-optional.txt  # solo si usas las capacidades opcionales
cp .env.example .env
```

Edita `.env` si necesitas cambiar el puerto, la URL de Ollama o el modelo.
El archivo `.env` no debe subirse al repositorio (ya está en `.gitignore`).

## Configuración

Todas las variables se leen de `.env` o del entorno del proceso. Las variables
de entorno tienen prioridad sobre el archivo.

| Variable | Valor por defecto | Descripción |
|---|---|---|
| `APP_HOST` | `0.0.0.0` | Interfaz de escucha del servidor. |
| `APP_PORT` | `8014` | Puerto HTTP del servidor. |
| `OLLAMA_URL` | `http://localhost:11434/api/generate` | Endpoint de generación de Ollama. |
| `OLLAMA_MODEL` | `deepseek-r1` | Modelo usado en las peticiones. |
| `OLLAMA_TIMEOUT` | `180` | Tiempo máximo de espera de Ollama, en segundos. |
| `MAX_PDF_MB` | `20` | Tamaño máximo del PDF subido. |

## Cómo ejecutar el proyecto

1. Asegúrate de que Ollama esté en ejecución y el modelo descargado:

   ```bash
   ollama serve
   ollama pull deepseek-r1
   ```

2. Activa el entorno virtual (si aún no lo hiciste):

   ```bash
   source .venv/bin/activate      # Windows: .venv\Scripts\activate
   ```

3. Arranca el servidor:

   ```bash
   python app.py
   ```

   Alternativa equivalente:

   ```bash
   uvicorn app:app --reload --host 0.0.0.0 --port 8014
   ```

4. Abre la interfaz en <http://localhost:8014>.
   La documentación automática de la API está en <http://localhost:8014/docs>.

5. Detén el servidor con `Ctrl+C`.

### Pruebas automatizadas

```bash
pip install -r requirements-dev.txt
pytest
```

Las pruebas sustituyen los clientes externos con `dependency_overrides`, por lo
que no requieren un servidor Ollama ni conexión a internet.

## Ejemplos de uso

### Desde la interfaz web

1. Rellena los campos del formulario.
2. Pulsa el botón correspondiente y revisa el resultado en el bloque de salida.

### Endpoints disponibles

| Método | Ruta | Descripción |
|---|---|---|
| `GET` | `/` | Sirve la interfaz web. |
| `POST` | `/extract_text/` | Extrae el texto de un PDF (OCR opcional). |
| `POST` | `/summarize/` | Resume un texto con Ollama. |

### Desde la API con `curl`

```bash
curl -X POST http://localhost:8014/extract_text/ -F "file=@documento.pdf"
```

```bash
curl -X POST http://localhost:8014/extract_text/ -F "file=@escaneado.pdf" -F "ocr=true"
```

```bash
curl -X POST http://localhost:8014/summarize/ -F "text=Texto largo que quieres resumir."
```

También puedes explorar y probar los endpoints desde Swagger UI en
<http://localhost:8014/docs>.

## Estructura de carpetas completa del proyecto (backend + frontend)

```text
pdf-text-extractor/
├── app.py                         # Punto de entrada del backend
├── pytest.ini                     # Configuración de pytest
├── requirements.txt               # Dependencias de ejecución
├── requirements-dev.txt           # Dependencias de pruebas
├── requirements-optional.txt      # Dependencias opcionales
├── ejemplo_extractor_pdf.pdf      # PDF de ejemplo para las pruebas
├── .env.example                   # Plantilla de variables de entorno
├── .gitignore
├── README.md
├── server/                        # Backend (FastAPI)
│   ├── __init__.py
│   ├── application.py             # Creación de la aplicación
│   ├── config.py                  # Configuración y rutas absolutas
│   ├── dependencies.py            # Inyección de dependencias
│   ├── logging_config.py          # Configuración de registros
│   ├── api/
│   │   ├── __init__.py
│   │   └── routes.py              # Endpoints HTTP
│   ├── schemas/
│   │   ├── __init__.py
│   │   └── responses.py           # Modelos Pydantic de respuesta
│   └── services/
│       ├── __init__.py
│       ├── ollama.py              # Cliente de Ollama
│       └── pdf_tools.py
├── static/                        # Frontend (HTML, CSS y JavaScript)
│   ├── index.html                 # Estructura de la interfaz
│   ├── style.css                  # Estilos
│   └── script.js                  # Lógica del navegador
└── tests/                         # Pruebas automatizadas
    ├── __init__.py
    └── test_api.py
```

El **backend** lo forman `app.py` y el paquete `server/`; el **frontend** está
en `static/` y se sirve desde la misma aplicación.

## Explicaciones breves de cada módulo

| Archivo | Responsabilidad |
|---|---|
| `app.py` | Punto de entrada. Conserva `python app.py` y `uvicorn app:app`; delega la creación de la aplicación en `server/application.py`. |
| `server/application.py` | Crea la instancia de FastAPI, configura los registros, monta `/static` y registra el enrutador. |
| `server/config.py` | Define `Settings` con `pydantic-settings`, lee `.env` y calcula la ruta absoluta de `static/`. |
| `server/dependencies.py` | Funciones `get_*` usadas con `Depends` para inyectar configuración, cliente de Ollama y servicios de dominio. |
| `server/logging_config.py` | Configura el formato y el nivel de los registros una sola vez por proceso. |
| `server/api/routes.py` | Expone la página de inicio y los endpoints del proyecto; traduce los errores del servicio a respuestas HTTP claras. |
| `server/schemas/responses.py` | Modelos Pydantic que validan y documentan la forma exacta de las respuestas. |
| `server/services/ollama.py` | Cliente de Ollama: arma el payload, aplica timeout, valida el estado HTTP, parsea el JSON y lanza errores propios. |
| `server/services/pdf_tools.py` | Extrae texto con PyMuPDF, aplica OCR opcional y resume con Ollama. |
| `static/index.html` | Estructura de la interfaz; no contiene CSS ni JavaScript en línea. |
| `static/style.css` | Estilos de la interfaz, incluida la clase `.error-message`. |
| `static/script.js` | Lógica del navegador: `fetch`, validación de la respuesta, renderizado seguro con `textContent` y manejo de errores. |
| `tests/test_api.py` | Pruebas de integración con `TestClient` y servicios simulados. |

## Solución de Problemas

| Síntoma | Causa probable | Solución |
|---|---|---|
| `Request to Ollama failed: ... Connection refused` | Ollama no está en ejecución. | Ejecuta `ollama serve` y comprueba `OLLAMA_URL`. |
| `model "..." not found` | El modelo no está descargado. | Ejecuta `ollama pull deepseek-r1`. |
| `Invalid JSON response from Ollama: ...` | La URL no apunta a Ollama o un proxy devuelve HTML. | Verifica `OLLAMA_URL` con `curl` y usa el endpoint `/api/generate`. |
| La petición tarda demasiado o termina en `500` | El modelo es grande y el equipo no tiene recursos suficientes. | Aumenta `OLLAMA_TIMEOUT` o usa un modelo más pequeño. |
| `address already in use` | El puerto 8014 está ocupado. | Detén el otro proceso o cambia `APP_PORT` en `.env`. |
| `ModuleNotFoundError: No module named 'server'` | El servidor se lanzó desde otra carpeta. | Entra en la carpeta del proyecto y ejecuta `python app.py`. |
| `ModuleNotFoundError: No module named 'multipart'` | Faltan dependencias de ejecución. | Activa el entorno virtual y ejecuta `pip install -r requirements.txt`. |
| `404` en `/static/...` | La carpeta `static/` no existe junto a `app.py`. | Conserva la estructura del proyecto o revisa `settings.static_dir`. |
| `422 Unprocessable Entity` | Falta un campo obligatorio del formulario. | Envía todos los campos indicados en la sección de ejemplos. |
| `500` con un mensaje genérico | El servicio externo falló; el detalle está en los registros. | Revisa la terminal donde corre Uvicorn para ver el error completo. |
| `500` al extraer texto | Falta PyMuPDF. | Ejecuta `pip install -r requirements.txt`. |
| `500` al activar OCR | Faltan dependencias o binarios del sistema. | Instala `requirements-optional.txt`, `tesseract` y `poppler`. |
| `413` al subir el PDF | El archivo supera `MAX_PDF_MB`. | Sube un PDF más pequeño o ajusta la variable. |

## Notas Adicionales

- La configuración se lee al arrancar: reinicia el servidor tras cambiar `.env`.
- Las pruebas usan dobles de prueba y no necesitan Ollama ni conexión a internet.
- La interfaz y la API se sirven desde el mismo origen, por lo que no hay CORS configurado.
- El modelo `deepseek-r1` puede tardar varios minutos en CPU con respuestas largas.
- El backend sirve `static/` desde una ruta absoluta calculada en `server/config.py`.
- Los registros incluyen fecha, nivel, módulo y mensaje; el detalle de los errores aparece en la terminal de Uvicorn.
- Para producción se recomienda desactivar `reload`, usar un proxy inverso y limitar el acceso a la red local.
- El OCR requiere `tesseract` y `poppler` instalados en el sistema, además de `requirements-optional.txt`.
- Si el PDF no contiene texto y el OCR está desactivado, la API devuelve `No text found in the PDF.`
- El PDF de ejemplo `ejemplo_extractor_pdf.pdf` se conserva para las pruebas automatizadas.
