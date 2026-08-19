"""Generación de resultados: CSV, bitácora y resumen."""

import sys
from datetime import datetime
from pathlib import Path
from typing import Any

from loguru import logger

from .config import LOGS_DIR, OUTPUT_PATH
from .models import Solicitud
from .submitter import SubmissionResult
from .submitter import SubmissionResult as SubmitterSubmissionResult


def setup_logging() -> None:
    """Configura loguru con archivo rotativo en LOGS_DIR."""
    logger.remove()
    logger.add(sys.stderr, level="INFO", format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{message}</cyan>")
    logger.add(
        LOGS_DIR / "bot.log",
        rotation="1 day",
        retention="7 days",
        level="DEBUG",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {message}",
        encoding="utf-8",
    )


def guardar_resultados(
    solicitudes: list[Solicitud],
    resultados: list[SubmitterSubmissionResult],
    input_file: Path,
    output_base: Path = OUTPUT_PATH,
) -> Path:
    """Escribe CSV de resultados en output_base con sufijo de fecha del input.

    Columnas: 13 originales + resultado_envio + error_envio
    """
    import pandas as pd

    from .utils import output_filename

    output_path = output_filename(input_file, Path(input_file).parent, output_base)

    rows: list[dict[str, Any]] = []
    for sol, res in zip(solicitudes, resultados, strict=False):
        row = {
            "First Name": sol.persona.first_name,
            "Last Name": sol.persona.last_name,
            "Company Name": sol.persona.company_name,
            "Role in Company": sol.persona.role_in_company,
            "Address": sol.persona.address,
            "Email": sol.persona.email,
            "Phone Number": sol.persona.phone_number,
            "tipo_solicitud": sol.tipo_solicitud,
            "fecha": sol.fecha.strftime("%Y/%m/%d"),
            "prioridad": sol.prioridad,
            "identificador": sol.identificador,
            "descripcion": sol.descripcion,
            "estado": sol.estado,
            "resultado_envio": res.resultado,
            "error_envio": res.error or "",
        }
        rows.append(row)

    df = pd.DataFrame(rows)
    df.to_csv(output_path, index=False, encoding="utf-8")
    logger.info(f"Resultados guardados en {output_path}")
    return output_path


def resumen_archivo(
    input_file: Path,
    total: int,
    validos: int,
    errores: int,
    duplicados: int,
    enviados: int,
    fallidos: int,
) -> None:
    """Imprime resumen de procesamiento por archivo."""
    print(f"\n{'='*60}")
    print(f"ARCHIVO: {input_file.name}")
    print(f"{'='*60}")
    print(f"  Total filas:      {total}")
    print(f"  Válidas:          {validos}")
    print(f"  Errores validación: {errores}")
    print(f"  Duplicados:       {duplicados}")
    print(f"  Enviados OK:      {enviados}")
    print(f"  Fallidos:         {fallidos}")
    print(f"{'='*60}\n")


def resumen_global(
    total_archivos: int,
    total_filas: int,
    total_validos: int,
    total_errores: int,
    total_duplicados: int,
    total_enviados: int,
    total_fallidos: int,
) -> None:
    """Imprime resumen global de la ejecución."""
    print(f"\n{'='*60}")
    print(f"RESUMEN GLOBAL")
    print(f"{'='*60}")
    print(f"  Archivos procesados: {total_archivos}")
    print(f"  Total filas:         {total_filas}")
    print(f"  Válidas:             {total_validos}")
    print(f"  Errores validación:  {total_errores}")
    print(f"  Duplicados:          {total_duplicados}")
    print(f"  Enviados OK:         {total_enviados}")
    print(f"  Fallidos:            {total_fallidos}")
    print(f"{'='*60}\n")