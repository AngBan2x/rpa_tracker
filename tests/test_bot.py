"""Suite de pruebas unitarias e integración para el bot RPA."""

import tempfile
from datetime import date
from pathlib import Path

import pandas as pd
import pytest

from rpa_tracker.models import (
    COLUMNAS_ARCHIVO,
    Persona,
    ProcessableInputFile,
    ProcessableOutputFile,
    Solicitud,
)
from rpa_tracker.readers import CsvReader, XlsxReader, reader_factory
from rpa_tracker.services import classify, deduplicate, validate
from rpa_tracker.tracker import get_unprocessed_files


class TestProcessableFileEquality:
    """Pruebas de igualdad polimórfica entre Input y Output."""

    def test_input_equals_output_same_path(self):
        """Un input y output con misma path_dir son iguales."""
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            input_dir = base / "input"
            output_dir = base / "output"
            input_dir.mkdir()
            output_dir.mkdir()

            rel = "2028/01/15/solicitudes.csv"
            input_file = input_dir / rel
            output_file = output_dir / rel
            input_file.parent.mkdir(parents=True)
            output_file.parent.mkdir(parents=True)
            input_file.write_text("test")
            output_file.write_text("test")

            pi = ProcessableInputFile(full_path=input_file, base_dir=input_dir)
            po = ProcessableOutputFile(full_path=output_file, base_dir=output_dir)

            assert pi == po
            assert hash(pi) == hash(po)

    def test_different_paths_not_equal(self):
        """Rutas diferentes no son iguales."""
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            input_dir = base / "input"
            input_dir.mkdir()

            f1 = input_dir / "2028/01/15/a.csv"
            f2 = input_dir / "2028/01/16/b.csv"
            f1.parent.mkdir(parents=True)
            f2.parent.mkdir(parents=True)
            f1.write_text("test")
            f2.write_text("test")

            pi1 = ProcessableInputFile(full_path=f1, base_dir=input_dir)
            pi2 = ProcessableInputFile(full_path=f2, base_dir=input_dir)

            assert pi1 != pi2


class TestGetUnprocessedFiles:
    """Pruebas de detección de archivos pendientes."""

    def test_unprocessed_files_with_nested_dates(self):
        """Detecta archivos en subcarpetas con fechas."""
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            input_dir = base / "input"
            output_dir = base / "output"
            input_dir.mkdir()
            output_dir.mkdir()

            # Input: 3 archivos en distintas fechas
            (input_dir / "2028/01/15").mkdir(parents=True)
            (input_dir / "2028/01/16").mkdir(parents=True)
            (input_dir / "2028/01/15/a.csv").write_text("col1\n1")
            (input_dir / "2028/01/15/b.csv").write_text("col1\n2")
            (input_dir / "2028/01/16/c.csv").write_text("col1\n3")

            # Output: solo uno procesado
            (output_dir / "2028/01/15").mkdir(parents=True)
            (output_dir / "2028/01/15/a.csv").write_text("col1\n1")

            pendientes = get_unprocessed_files(input_dir, output_dir)

            assert len(pendientes) == 2
            paths = {p.path_dir for p in pendientes}
            assert "2028/01/15/b.csv" in paths
            assert "2028/01/16/c.csv" in paths

    def test_all_processed_returns_empty(self):
        """Si todos procesados, retorna conjunto vacío."""
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            input_dir = base / "input"
            output_dir = base / "output"
            input_dir.mkdir()
            output_dir.mkdir()

            (input_dir / "2028/01/15").mkdir(parents=True)
            (output_dir / "2028/01/15").mkdir(parents=True)
            (input_dir / "2028/01/15/a.csv").write_text("col1\n1")
            (output_dir / "2028/01/15/a.csv").write_text("col1\n1")

            pendientes = get_unprocessed_files(input_dir, output_dir)
            assert len(pendientes) == 0


class TestPydanticModels:
    """Pruebas de validación de modelos Pydantic."""

    def test_persona_valid_email(self):
        """Persona acepta email válido."""
        p = Persona(
            first_name="Juan",
            last_name="Pérez",
            company_name="ACME",
            role_in_company="Developer",
            address="Calle 123",
            email="juan@acme.com",
            phone_number="555-1234",
        )
        assert p.email == "juan@acme.com"

    def test_persona_invalid_email_raises(self):
        """Persona rechaza email inválido."""
        with pytest.raises(Exception):
            Persona(
                first_name="Juan",
                last_name="Pérez",
                company_name="ACME",
                role_in_company="Developer",
                address="Calle 123",
                email="no-es-email",
                phone_number="555-1234",
            )

    def test_persona_empty_field_raises(self):
        """Persona rechaza campos vacíos."""
        with pytest.raises(Exception):
            Persona(
                first_name="",
                last_name="Pérez",
                company_name="ACME",
                role_in_company="Developer",
                address="Calle 123",
                email="juan@acme.com",
                phone_number="555-1234",
            )

    def test_solicitud_valid_date_format(self):
        """Solicitud acepta formato YYYY/MM/DD."""
        persona = Persona(
            first_name="Juan", last_name="Pérez", company_name="ACME",
            role_in_company="Dev", address="Calle 123",
            email="juan@acme.com", phone_number="555-1234",
        )
        s = Solicitud(
            persona=persona,
            tipo_solicitud="reclamo",
            fecha="2028/01/15",
            prioridad="alta",
            identificador="ID-001",
            descripcion="Test",
            estado="pendiente",
        )
        assert s.fecha == date(2028, 1, 15)

    def test_solicitud_invalid_date_raises(self):
        """Solicitud rechaza formato de fecha inválido."""
        persona = Persona(
            first_name="Juan", last_name="Pérez", company_name="ACME",
            role_in_company="Dev", address="Calle 123",
            email="juan@acme.com", phone_number="555-1234",
        )
        with pytest.raises(Exception):
            Solicitud(
                persona=persona,
                tipo_solicitud="reclamo",
                fecha="15/01/2028",
                prioridad="alta",
                identificador="ID-001",
                descripcion="Test",
                estado="pendiente",
            )

    def test_solicitud_prioridad_literal(self):
        """Solicitud valida prioridad como Literal."""
        persona = Persona(
            first_name="Juan", last_name="Pérez", company_name="ACME",
            role_in_company="Dev", address="Calle 123",
            email="juan@acme.com", phone_number="555-1234",
        )
        s = Solicitud(
            persona=persona,
            tipo_solicitud="reclamo",
            fecha="2028/01/15",
            prioridad="media",
            identificador="ID-001",
            descripcion="Test",
            estado="pendiente",
        )
        assert s.prioridad == "media"

    def test_solicitud_invalid_prioridad_raises(self):
        """Solicitud rechaza prioridad inválida."""
        persona = Persona(
            first_name="Juan", last_name="Pérez", company_name="ACME",
            role_in_company="Dev", address="Calle 123",
            email="juan@acme.com", phone_number="555-1234",
        )
        with pytest.raises(Exception):
            Solicitud(
                persona=persona,
                tipo_solicitud="reclamo",
                fecha="2028/01/15",
                prioridad="urgente",
                identificador="ID-001",
                descripcion="Test",
                estado="pendiente",
            )


class TestReaderFactory:
    """Pruebas del factory de lectores."""

    def test_factory_csv(self):
        """factory retorna CsvReader para .csv."""
        reader = reader_factory(".csv")
        assert isinstance(reader, CsvReader)

    def test_factory_xlsx(self):
        """factory retorna XlsxReader para .xlsx."""
        reader = reader_factory(".xlsx")
        assert isinstance(reader, XlsxReader)

    def test_factory_unknown_raises(self):
        """factory lanza error para extensión desconocida."""
        from rpa_tracker.exceptions import FileReadError
        with pytest.raises(FileReadError):
            reader_factory(".txt")


class TestServices:
    """Pruebas de servicios de negocio."""

    def make_df(self, rows: list[dict]) -> pd.DataFrame:
        """Crea DataFrame con columnas requeridas."""
        df = pd.DataFrame(rows)
        for col in COLUMNAS_ARCHIVO:
            if col not in df.columns:
                df[col] = ""
        return df[COLUMNAS_ARCHIVO]

    def test_validate_returns_valid_and_errors(self):
        """validate separa válidos e inválidos."""
        df = self.make_df([{
            "First Name": "Juan", "Last Name": "Pérez", "Company Name": "ACME",
            "Role in Company": "Dev", "Address": "Calle 123",
            "Email": "juan@acme.com", "Phone Number": "555-1234",
            "tipo_solicitud": "reclamo", "fecha": "2028/01/15",
            "prioridad": "alta", "identificador": "ID-001",
            "descripcion": "Test", "estado": "pendiente",
        }, {
            "First Name": "", "Last Name": "Pérez", "Company Name": "ACME",
            "Role in Company": "Dev", "Address": "Calle 123",
            "Email": "juan@acme.com", "Phone Number": "555-1234",
            "tipo_solicitud": "reclamo", "fecha": "2028/01/15",
            "prioridad": "alta", "identificador": "ID-002",
            "descripcion": "Test", "estado": "pendiente",
        }])
        validos, errores = validate(df)
        assert len(validos) == 1
        assert len(errores) == 1
        assert errores[0]["fila"] == 3

    def test_deduplicate_keeps_first(self):
        """deduplicate mantiene primera ocurrencia por email."""
        df = self.make_df([{
            "First Name": "Juan", "Last Name": "Pérez", "Company Name": "ACME",
            "Role in Company": "Dev", "Address": "Calle 123",
            "Email": "juan@acme.com", "Phone Number": "555-1234",
            "tipo_solicitud": "reclamo", "fecha": "2028/01/15",
            "prioridad": "alta", "identificador": "ID-001",
            "descripcion": "Test 1", "estado": "pendiente",
        }, {
            "First Name": "Juan", "Last Name": "Pérez", "Company Name": "ACME",
            "Role in Company": "Dev", "Address": "Calle 123",
            "Email": "juan@acme.com", "Phone Number": "555-1234",
            "tipo_solicitud": "reclamo", "fecha": "2028/01/15",
            "prioridad": "alta", "identificador": "ID-002",
            "descripcion": "Test 2", "estado": "pendiente",
        }])
        validos, _ = validate(df)
        unicos, duplicados = deduplicate(validos)
        assert len(unicos) == 1
        assert len(duplicados) == 1
        assert unicos[0].identificador == "ID-001"

    def test_classify_groups_by_tipo(self):
        """classify agrupa por tipo_solicitud."""
        df = self.make_df([{
            "First Name": "Juan", "Last Name": "Pérez", "Company Name": "ACME",
            "Role in Company": "Dev", "Address": "Calle 123",
            "Email": "juan@acme.com", "Phone Number": "555-1234",
            "tipo_solicitud": "reclamo", "fecha": "2028/01/15",
            "prioridad": "alta", "identificador": "ID-001",
            "descripcion": "Test", "estado": "pendiente",
        }, {
            "First Name": "Ana", "Last Name": "García", "Company Name": "ACME",
            "Role in Company": "Dev", "Address": "Calle 456",
            "Email": "ana@acme.com", "Phone Number": "555-5678",
            "tipo_solicitud": "consulta", "fecha": "2028/01/15",
            "prioridad": "media", "identificador": "ID-002",
            "descripcion": "Test", "estado": "pendiente",
        }])
        validos, _ = validate(df)
        unicos, _ = deduplicate(validos)
        grupos = classify(unicos)
        assert "reclamo" in grupos
        assert "consulta" in grupos
        assert len(grupos["reclamo"]) == 1
        assert len(grupos["consulta"]) == 1