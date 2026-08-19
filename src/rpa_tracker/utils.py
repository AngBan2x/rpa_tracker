"""Helpers de rutas."""

from datetime import date
from pathlib import Path


def output_filename(input_file: Path, input_base: Path, output_base: Path) -> Path:
    """Calcula la ruta del archivo de salida con sufijo de fecha extraída del input.

    Mantiene estructura plana en output_base con nombre: {stem}_{YYYYMMDD}.csv
    """
    try:
        rel = input_file.relative_to(input_base)
        parts = rel.parts
        if len(parts) >= 3:
            year, month, day = parts[0], parts[1], parts[2]
            try:
                file_date = date(int(year), int(month), int(day))
                date_suffix = file_date.strftime("%Y%m%d")
            except ValueError:
                date_suffix = date.today().strftime("%Y%m%d")
        else:
            date_suffix = date.today().strftime("%Y%m%d")
    except ValueError:
        date_suffix = date.today().strftime("%Y%m%d")

    output_name = f"{input_file.stem}_{date_suffix}.csv"
    output_path = output_base / output_name
    output_path.parent.mkdir(parents=True, exist_ok=True)
    return output_path