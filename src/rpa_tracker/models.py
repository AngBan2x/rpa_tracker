"""Modelos de datos con Pydantic y Template Method para tracking."""

from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, EmailStr, field_validator


COLUMNAS_ARCHIVO = [
    "First Name",
    "Last Name",
    "Company Name",
    "Role in Company",
    "Address",
    "Email",
    "Phone Number",
    "tipo_solicitud",
    "fecha",
    "prioridad",
    "identificador",
    "descripcion",
    "estado",
]


@dataclass(frozen=True, eq=False)
class BaseProcessableFile:
    """Clase base para archivos procesables con Template Method."""

    full_path: Path
    base_dir: Path

    @property
    def path_dir(self) -> str:
        """Ruta relativa POSIX con respecto a base_dir."""
        try:
            rel = self.full_path.relative_to(self.base_dir)
        except ValueError:
            rel = Path(self.full_path.name)
        return rel.as_posix()

    @property
    def date_parts(self) -> tuple[int, int, int]:
        """Extrae (year, month, day) de la estructura YYYY/MM/DD/."""
        parts = self.path_dir.split("/")
        if len(parts) >= 3:
            try:
                return int(parts[0]), int(parts[1]), int(parts[2])
            except ValueError:
                pass
        today = date.today()
        return today.year, today.month, today.day

    @property
    def year(self) -> int:
        return self.date_parts[0]

    @property
    def month(self) -> int:
        return self.date_parts[1]

    @property
    def day(self) -> int:
        return self.date_parts[2]

    @property
    def date(self) -> date:
        y, m, d = self.date_parts
        try:
            return date(y, m, d)
        except ValueError:
            return date.today()

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, BaseProcessableFile):
            return NotImplemented
        return self.path_dir == other.path_dir

    def __hash__(self) -> int:
        return hash(self.path_dir)


@dataclass(frozen=True, eq=False)
class ProcessableInputFile(BaseProcessableFile):
    """Archivo de entrada pendiente de procesar."""
    pass


@dataclass(frozen=True, eq=False)
class ProcessableOutputFile(BaseProcessableFile):
    """Archivo de salida ya procesado."""
    pass


class Persona(BaseModel):
    """Datos personales mapeables al formulario web."""

    first_name: str
    last_name: str
    company_name: str
    role_in_company: str
    address: str
    email: EmailStr
    phone_number: str

    @field_validator("first_name", "last_name", "company_name", "role_in_company", "address", "phone_number", mode="before")
    @classmethod
    def not_empty(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("Campo no puede estar vacío")
        return v.strip()


class Solicitud(BaseModel):
    """Solicitud completa: persona + datos de negocio."""

    persona: Persona
    tipo_solicitud: str
    fecha: date
    prioridad: Literal["alta", "media", "baja"]
    identificador: str
    descripcion: str
    estado: Literal["pendiente", "en_proceso", "completada"]

    @field_validator("fecha", mode="before")
    @classmethod
    def parse_fecha(cls, v: str | date) -> date:
        if isinstance(v, date):
            return v
        if not isinstance(v, str):
            raise ValueError("Fecha debe ser string o date")
        for fmt in ("%Y/%m/%d",):
            try:
                return datetime.strptime(v.strip(), fmt).date()
            except ValueError:
                continue
        raise ValueError(f"Formato de fecha inválido: {v}. Esperado YYYY/MM/DD")

    @field_validator("identificador", "descripcion", mode="before")
    @classmethod
    def not_empty_str(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("Campo no puede estar vacío")
        return v.strip()

    @classmethod
    def from_row(cls, row: dict) -> "Solicitud":
        """Crea una Solicitud desde una fila del DataFrame."""
        persona = Persona(
            first_name=row["First Name"],
            last_name=row["Last Name"],
            company_name=row["Company Name"],
            role_in_company=row["Role in Company"],
            address=row["Address"],
            email=row["Email"],
            phone_number=row["Phone Number"],
        )
        return cls(
            persona=persona,
            tipo_solicitud=row["tipo_solicitud"],
            fecha=row["fecha"],
            prioridad=row["prioridad"],
            identificador=row["identificador"],
            descripcion=row["descripcion"],
            estado=row["estado"],
        )