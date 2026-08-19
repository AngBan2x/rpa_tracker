# RPA Tracker v1.1.0 - Generador de Datos de Prueba

## Nuevas Características

- **Generador de Datos de Prueba** (`src/rpa_tracker/generate_test_data.py`): Crea archivos CSV/XLSX realistas con estructura de directorios por fecha
- **Integración Faker (es_ES)**: Nombres, emails, direcciones, empresas y teléfonos en español
- **Interfaz CLI**: `--count`, `--rows`, `--date`, `--format` (csv/xlsx/both), `--scenarios`, `--clean`, `--seed`
- **Generación de Casos Edge** (`--scenarios`): Filas inválidas, emails duplicados, fechas malformadas, violaciones de enums, archivos vacíos
- **Salidas Reproducibles**: `--seed` para datos de prueba consistentes entre ejecuciones

## Uso

```bash
# Instalar nueva dependencia
pdm add -d faker

# Generar datos de prueba
pdm run python -m rpa_tracker.generate_test_data --count 5 --rows 20 --scenarios
```

## Ejemplos

```bash
# Básico: 5 archivos x 20 filas (CSV + XLSX) en input/ con fecha de hoy
pdm run python -m rpa_tracker.generate_test_data --count 5 --rows 20

# Solo CSV con casos edge
pdm run python -m rpa_tracker.generate_test_data --format csv --scenarios --count 3

# Limpiar input/ antes de generar 10 archivos
pdm run python -m rpa_tracker.generate_test_data --clean --count 10

# Fecha específica y seed reproducible
pdm run python -m rpa_tracker.generate_test_data --date 2028/01/15 --seed 42
```

## Testing

- Todos los 17 tests existentes pasan
- El generador produce entradas válidas que pasan el pipeline de validación del bot
- Casos edge verificados manualmente para confirmar detección por el validador

## Cambios en Archivos

- `pyproject.toml`: Agregado `faker>=24.0` a dependencias dev
- `src/rpa_tracker/generate_test_data.py`: **NUEVO** - Módulo generador completo
- `README.md`: Agregada sección "Generador de Datos de Prueba" con ejemplos
- `README.md`: Actualizada estructura de directorios y versión a 1.1.0