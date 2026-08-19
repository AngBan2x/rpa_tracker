"""Lectura de archivos con pandas (patrón Strategy + Factory)."""

from abc import ABC, abstractmethod
from pathlib import Path

import pandas as pd

from .config import INPUT_PATH, OUTPUT_PATH
from .models import COLUMNAS_ARCHIVO
from .exceptions import FileReadError


class BaseReader(ABC):
    """Clase abstracta de lector de archivos."""

    @abstractmethod
    def read(self, filepath: Path) -> pd.DataFrame:
        """Lee el archivo y retorna DataFrame validado."""
        pass

    def _validate_columns(self, df: pd.DataFrame, filepath: Path) -> None:
        """Valida que el DataFrame tenga todas las columnas esperadas."""
        missing = set(COLUMNAS_ARCHIVO) - set(df.columns)
        if missing:
            raise FileReadError(f"Archivo {filepath} faltan columnas: {missing}")


class CsvReader(BaseReader):
    """Lector para archivos CSV."""

    def read(self, filepath: Path) -> pd.DataFrame:
        try:
            df = pd.read_csv(filepath, dtype=str, encoding="utf-8")
        except UnicodeDecodeError:
            df = pd.read_csv(filepath, dtype=str, encoding="latin-1")
        except Exception as e:
            raise FileReadError(f"Error leyendo CSV {filepath}: {e}") from e

        self._validate_columns(df, filepath)
        return df.fillna("")


class XlsxReader(BaseReader):
    """Lector para archivos Excel."""

    def read(self, filepath: Path) -> pd.DataFrame:
        try:
            df = pd.read_excel(filepath, engine="openpyxl", dtype=str)
        except Exception as e:
            raise FileReadError(f"Error leyendo XLSX {filepath}: {e}") from e

        self._validate_columns(df, filepath)
        return df.fillna("")


def reader_factory(extension: str) -> BaseReader:
    """Retorna el lector según la extensión."""
    ext = extension.lower()
    if ext == ".csv":
        return CsvReader()
    if ext in (".xlsx", ".xls"):
        return XlsxReader()
    raise FileReadError(f"Extensión no soportada: {extension}")