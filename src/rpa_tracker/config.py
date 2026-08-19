"""Configuración del bot desde .env.

Carga variables de entorno con python-dotenv.
Expone INPUT_PATH, OUTPUT_PATH, WEB_FORM_URL, HEADLESS como constantes.
Usa rutas relativas con defaults razonables.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent.parent

INPUT_PATH = Path(os.getenv("INPUT_PATH", BASE_DIR / "input")).resolve()
OUTPUT_PATH = Path(os.getenv("OUTPUT_PATH", BASE_DIR / "output")).resolve()
WEB_FORM_URL = os.getenv("WEB_FORM_URL", "https://example.com/form")
HEADLESS = os.getenv("HEADLESS", "true").lower() in ("true", "1", "yes")

LOGS_DIR = Path(os.getenv("LOGS_DIR", BASE_DIR / "logs")).resolve()

for path in (INPUT_PATH, OUTPUT_PATH, LOGS_DIR):
    path.mkdir(parents=True, exist_ok=True)