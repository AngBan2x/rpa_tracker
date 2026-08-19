"""Generador de datos de prueba para RPA Tracker.

Genera archivos CSV/XLSX válidos con estructura de directorios por fecha (YYYY/MM/DD/).
Usa Faker (es_ES) para datos realistas en español.

Uso:
    pdm run python -m rpa_tracker.generate_test_data [OPCIONES]

Ejemplos:
    # Básico: 5 archivos x 20 filas (CSV + XLSX) en input/ con fecha de hoy
    pdm run python -m rpa_tracker.generate_test_data --count 5 --rows 20

    # Solo CSV con casos edge (inválidos, duplicados, fechas malformadas)
    pdm run python -m rpa_tracker.generate_test_data --format csv --scenarios --count 3

    # Limpiar input/ antes de generar 10 archivos
    pdm run python -m rpa_tracker.generate_test_data --clean --count 10

    # Fecha específica y seed reproducible
    pdm run python -m rpa_tracker.generate_test_data --date 2028/01/15 --seed 42
"""

import argparse
import csv
import random
import shutil
import sys
from datetime import date, datetime
from pathlib import Path
from typing import List

from faker import Faker
from openpyxl import Workbook

from .models import COLUMNAS_ARCHIVO

FILE_TYPES = ["solicitudes", "pedidos", "reclamos", "consultas", "cotizaciones"]
PRIORIDADES = ["alta", "media", "baja"]
ESTADOS = ["pendiente", "en_proceso", "completada"]


class TestDataGenerator:
    """Generador de archivos de prueba para RPA Tracker."""

    def __init__(
        self,
        output_dir: Path,
        seed: int | None = None,
        locale: str = "es_ES",
    ):
        self.output_dir = Path(output_dir)
        self.fake = Faker(locale)
        if seed is not None:
            random.seed(seed)
            Faker.seed(seed)

    def _generate_valid_row(self) -> dict:
        """Genera una fila válida con todos los campos requeridos."""
        return {
            "First Name": self.fake.first_name(),
            "Last Name": self.fake.last_name(),
            "Company Name": self.fake.company(),
            "Role in Company": self.fake.job(),
            "Address": self.fake.street_address(),
            "Email": self.fake.unique.email(),
            "Phone Number": self.fake.phone_number()[:20],
            "tipo_solicitud": random.choice(FILE_TYPES),
            "fecha": date.today().strftime("%Y/%m/%d"),
            "prioridad": random.choice(PRIORIDADES),
            "identificador": f"{random.choice(FILE_TYPES)[:3].upper()}-{random.randint(1000, 9999)}",
            "descripcion": self.fake.sentence(nb_words=10),
            "estado": random.choice(ESTADOS),
        }

    def _generate_invalid_row(self, invalid_type: str) -> dict:
        """Genera una fila inválida según el tipo de error."""
        row = self._generate_valid_row()

        if invalid_type == "missing_field":
            field = random.choice([c for c in COLUMNAS_ARCHIVO if c not in ("fecha", "prioridad", "estado")])
            row[field] = ""
        elif invalid_type == "invalid_email":
            row["Email"] = "no-es-un-email-valido"
        elif invalid_type == "malformed_date":
            row["fecha"] = "15/01/2028"
        elif invalid_type == "invalid_prioridad":
            row["prioridad"] = "urgente"
        elif invalid_type == "invalid_estado":
            row["estado"] = "cancelada"
        elif invalid_type == "duplicate_email":
            pass
        elif invalid_type == "empty_file":
            return {col: "" for col in COLUMNAS_ARCHIVO}

        return row

    def _generate_rows(
        self,
        num_rows: int,
        include_scenarios: bool = False,
        duplicate_emails: List[str] | None = None,
    ) -> List[dict]:
        """Genera una lista de filas, opcionalmente con casos edge."""
        rows = []

        if duplicate_emails is None:
            duplicate_emails = []

        valid_count = num_rows
        if include_scenarios:
            valid_count = max(1, num_rows - 3)

        for _ in range(valid_count):
            rows.append(self._generate_valid_row())

        if include_scenarios and num_rows > valid_count:
            scenario_types = [
                "missing_field",
                "invalid_email",
                "malformed_date",
                "invalid_prioridad",
                "invalid_estado",
            ]
            random.shuffle(scenario_types)
            for i, scenario in enumerate(scenario_types):
                if i < num_rows - valid_count:
                    rows.append(self._generate_invalid_row(scenario))

        if include_scenarios and duplicate_emails:
            dup_row = self._generate_valid_row()
            dup_row["Email"] = random.choice(duplicate_emails)
            rows.append(dup_row)

        random.shuffle(rows)
        return rows

    def _write_csv(self, filepath: Path, rows: List[dict]) -> None:
        """Escribe filas a archivo CSV."""
        filepath.parent.mkdir(parents=True, exist_ok=True)
        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=COLUMNAS_ARCHIVO)
            writer.writeheader()
            writer.writerows(rows)

    def _write_xlsx(self, filepath: Path, rows: List[dict]) -> None:
        """Escribe filas a archivo XLSX."""
        filepath.parent.mkdir(parents=True, exist_ok=True)
        wb = Workbook()
        ws = wb.active
        ws.append(COLUMNAS_ARCHIVO)
        for row in rows:
            ws.append([row.get(col, "") for col in COLUMNAS_ARCHIVO])
        wb.save(filepath)

    def generate(
        self,
        count: int = 5,
        rows_per_file: int = 20,
        target_date: date | None = None,
        formats: List[str] | None = None,
        include_scenarios: bool = False,
        clean: bool = False,
    ) -> List[Path]:
        """Genera archivos de prueba."""
        if formats is None:
            formats = ["csv", "xlsx"]

        if target_date is None:
            target_date = date.today()

        date_str = target_date.strftime("%Y/%m/%d")
        year, month, day = target_date.year, target_date.month, target_date.day

        if clean and self.output_dir.exists():
            shutil.rmtree(self.output_dir)

        duplicate_emails = [self.fake.unique.email() for _ in range(3)]
        generated_files = []

        for i in range(count):
            file_type = FILE_TYPES[i % len(FILE_TYPES)]
            file_num = i + 1
            base_name = f"{file_type}_{file_num:03d}"

            file_rows = self._generate_rows(
                rows_per_file,
                include_scenarios=include_scenarios,
                duplicate_emails=duplicate_emails,
            )

            for fmt in formats:
                if fmt == "csv":
                    filepath = self.output_dir / str(year) / f"{month:02d}" / f"{day:02d}" / f"{base_name}.csv"
                    self._write_csv(filepath, file_rows)
                elif fmt == "xlsx":
                    filepath = self.output_dir / str(year) / f"{month:02d}" / f"{day:02d}" / f"{base_name}.xlsx"
                    self._write_xlsx(filepath, file_rows)
                generated_files.append(filepath)

        return generated_files


def parse_date(date_str: str) -> date:
    """Parsea fecha en formato YYYY/MM/DD."""
    try:
        return datetime.strptime(date_str, "%Y/%m/%d").date()
    except ValueError:
        raise argparse.ArgumentTypeError(f"Formato de fecha inválido: {date_str}. Use YYYY/MM/DD")


def main():
    parser = argparse.ArgumentParser(
        description="Generador de datos de prueba para RPA Tracker",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "-c", "--count",
        type=int,
        default=5,
        help="Número de archivos a generar (default: 5)",
    )
    parser.add_argument(
        "-r", "--rows",
        type=int,
        default=20,
        help="Filas por archivo (default: 20)",
    )
    parser.add_argument(
        "-d", "--date",
        type=parse_date,
        default=date.today(),
        help="Fecha objetivo YYYY/MM/DD (default: hoy)",
    )
    parser.add_argument(
        "-f", "--format",
        choices=["csv", "xlsx", "both"],
        default="both",
        help="Formato de salida (default: both)",
    )
    parser.add_argument(
        "-s", "--scenarios",
        action="store_true",
        help="Incluir casos edge: campos faltantes, emails inválidos, fechas malformadas, enums inválidos, duplicados",
    )
    parser.add_argument(
        "--clean",
        action="store_true",
        help="Eliminar directorio output/ antes de generar",
    )
    parser.add_argument(
        "-o", "--output-dir",
        type=Path,
        default=Path("input"),
        help="Directorio base de salida (default: input/)",
    )
    parser.add_argument(
        "--seed",
        type=int,
        help="Semilla aleatoria para reproducibilidad",
    )

    args = parser.parse_args()

    formats = ["csv", "xlsx"] if args.format == "both" else [args.format]

    generator = TestDataGenerator(
        output_dir=args.output_dir,
        seed=args.seed,
    )

    try:
        files = generator.generate(
            count=args.count,
            rows_per_file=args.rows,
            target_date=args.date,
            formats=formats,
            include_scenarios=args.scenarios,
            clean=args.clean,
        )
        print(f"Generados {len(files)} archivo(s) en {args.output_dir}:")
        for f in files:
            print(f"  {f}")
        return 0
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())