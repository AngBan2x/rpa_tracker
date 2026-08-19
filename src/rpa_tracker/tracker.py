"""Detección de archivos ya procesados usando conjuntos."""

from pathlib import Path

from .models import ProcessableInputFile, ProcessableOutputFile


VALID_EXTENSIONS = (".csv", ".xlsx")


def get_unprocessed_files(
    input_dir: Path,
    output_dir: Path,
    valid_extensions: tuple[str, ...] = VALID_EXTENSIONS,
) -> set[ProcessableInputFile]:
    """Retorna archivos de entrada pendientes de procesar usando diferencia de conjuntos.

    1. Recorre recursivamente input_dir creando ProcessableInputFile
    2. Recorre recursivamente output_dir creando ProcessableOutputFile
    3. Retorna inputs - outputs (basado en path_dir)
    """
    input_files: set[ProcessableInputFile] = set()
    output_files: set[ProcessableOutputFile] = set()

    if input_dir.exists():
        for filepath in input_dir.rglob("*"):
            if filepath.is_file() and filepath.suffix.lower() in valid_extensions:
                input_files.add(ProcessableInputFile(full_path=filepath, base_dir=input_dir))

    if output_dir.exists():
        for filepath in output_dir.rglob("*"):
            if filepath.is_file() and filepath.suffix.lower() in valid_extensions:
                output_files.add(ProcessableOutputFile(full_path=filepath, base_dir=output_dir))

    return input_files - output_files