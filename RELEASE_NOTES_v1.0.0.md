# RPA Tracker v1.0.0 - Versión Inicial

## Características Principales

- **Tracking por Template Method**: Igualdad polimórfica entre `ProcessableInputFile` y `ProcessableOutputFile` mediante `path_dir` para detección de archivos no procesados usando diferencia de conjuntos
- **Modelos Pydantic**: `Persona` (validación EmailStr) + `Solicitud` (fecha formato YYYY/MM/DD, enums Literal para prioridad/estado)
- **Lectores Strategy+Factory**: `CsvReader`/`XlsxReader` con validación estricta de 13 columnas (advierte y aborta si faltan columnas)
- **Lógica de Negocio**: Validación fila a fila → deduplicación por email → clasificación por tipo_solicitud
- **WebSubmitter con Playwright**: Chromium headless, rellena campos del formulario por selectores name/id
- **Reporter con Loguru**: Logs rotativos diarios (retención 7 días) + salida CSV con sufijo de fecha extraída del path de entrada
- **Pipeline Orquestador**: tracker → readers → services → submitter → reporter
- **17 Tests Unitarios/Integración**: Cubren igualdad tracking, detección archivos, validación Pydantic, factory lectores, lógica de negocio
- **Gestión de Dependencias PDM**: Empaquetado moderno de Python
- **Scripts Daemon Multiplataforma**: `run.bat` (Windows) / `run.sh` (Linux) con loop 60s y pausa/reanudación

## Uso

```bash
pdm install
pdm run python -m playwright install chromium
cp .env.example .env  # configurar WEB_FORM_URL, etc.
pdm run python -m rpa_tracker.main        # ejecución única
./run.sh  # o run.bat                     # modo daemon (loop 60s)
```

## Arquitectura

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐     ┌────────────────┐     ┌─────────────┐
│  Tracker    │────▶│  Readers    │────▶│  Services   │────▶│  Submitter     │────▶│  Reporter   │
│ (set diff)  │     │(Strategy+   │     │(validate,   │     │(Playwright)   │     │(Loguru +    │
│             │     │ Factory)    │     │ dedup,     │     │               │     │ CSV)        │
└─────────────┘     └─────────────┘     │ classify)   │     └────────────────┘     └─────────────┘
                                        └─────────────┘
```

## Estructura de Directorios

```
rpa_tracker/
├── input/                      # Archivos entrada: YYYY/MM/DD/*.csv|xlsx
├── output/                     # Archivos salida: plano con sufijo _YYYYMMDD
├── logs/                       # Logs rotativos diarios (retención 7 días)
├── src/rpa_tracker/            # Paquete principal
├── tests/                      # Tests unitarios/integración
├── pyproject.toml              # Configuración PDM
├── .env.example                # Plantilla variables de entorno
├── LICENSE                     # Licencia MIT
├── run.bat                     # Windows: loop 60s con pausa/reanudación
└── run.sh                      # Linux/macOS: loop 60s con pausa/reanudación
```