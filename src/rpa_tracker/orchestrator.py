"""Orquestador del pipeline."""

from pathlib import Path

from .config import INPUT_PATH, OUTPUT_PATH, WEB_FORM_URL, HEADLESS
from .models import Solicitud
from .readers import reader_factory
from .reporter import setup_logging, guardar_resultados, resumen_archivo, resumen_global
from .services import validate, deduplicate, classify
from .submitter import WebSubmitter, SubmissionResult
from .tracker import get_unprocessed_files
from .utils import output_filename
from loguru import logger


class Orchestrator:
    """Coordina el pipeline completo de procesamiento."""

    def __init__(
        self,
        input_dir: Path = INPUT_PATH,
        output_dir: Path = OUTPUT_PATH,
        form_url: str = WEB_FORM_URL,
        headless: bool = HEADLESS,
    ):
        self.input_dir = input_dir
        self.output_dir = output_dir
        self.form_url = form_url
        self.headless = headless
        self.submitter = WebSubmitter(form_url, headless)

        # Contadores globales
        self.total_archivos = 0
        self.total_filas = 0
        self.total_validos = 0
        self.total_errores = 0
        self.total_duplicados = 0
        self.total_enviados = 0
        self.total_fallidos = 0

    def run(self) -> None:
        """Ejecuta el proceso completo."""
        setup_logging()
        logger.info("Iniciando procesamiento de solicitudes")

        try:
            pendientes = get_unprocessed_files(self.input_dir, self.output_dir)
        except Exception as e:
            logger.error(f"Error detectando archivos pendientes: {e}")
            return

        if not pendientes:
            logger.info("No hay archivos pendientes de procesar")
            resumen_global(0, 0, 0, 0, 0, 0, 0)
            return

        logger.info(f"Archivos pendientes: {len(pendientes)}")

        for input_file in sorted(pendientes, key=lambda f: f.path_dir):
            self.total_archivos += 1
            self._process_file(input_file)

        resumen_global(
            self.total_archivos,
            self.total_filas,
            self.total_validos,
            self.total_errores,
            self.total_duplicados,
            self.total_enviados,
            self.total_fallidos,
        )
        logger.info("Procesamiento completado")

    def _process_file(self, input_file) -> None:
        """Procesa un archivo individual."""
        logger.info(f"Procesando: {input_file.path_dir}")

        try:
            reader = reader_factory(input_file.full_path.suffix)
            df = reader.read(input_file.full_path)
        except Exception as e:
            logger.error(f"Error leyendo {input_file.path_dir}: {e}")
            return

        total = len(df)
        self.total_filas += total

        validos, errores = validate(df)
        self.total_validos += len(validos)
        self.total_errores += len(errores)

        unicos, duplicados = deduplicate(validos)
        self.total_duplicados += len(duplicados)

        if not unicos:
            logger.warning(f"Sin solicitudes únicas para procesar en {input_file.path_dir}")
            resumen_archivo(input_file.full_path, total, len(validos), len(errores), len(duplicados), 0, 0)
            return

        resultados = self.submitter.submit(unicos)
        enviados = sum(1 for r in resultados if r.resultado == "exitoso")
        fallidos = sum(1 for r in resultados if r.resultado == "fallido")
        self.total_enviados += enviados
        self.total_fallidos += fallidos

        guardar_resultados(unicos, resultados, input_file.full_path, self.output_dir)

        resumen_archivo(
            input_file.full_path,
            total,
            len(validos),
            len(errores),
            len(duplicados),
            enviados,
            fallidos,
        )