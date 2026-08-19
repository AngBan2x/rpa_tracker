"""Envío de solicitudes al formulario web (Playwright)."""

from dataclasses import dataclass
from typing import Any

from playwright.sync_api import sync_playwright

from .models import Solicitud


@dataclass
class SubmissionResult:
    """Resultado de envío de una solicitud."""
    identificador: str
    resultado: str
    error: str | None = None


class WebSubmitter:
    """Registra solicitudes en el formulario web usando Playwright."""

    def __init__(self, form_url: str, headless: bool = True):
        self.form_url = form_url
        self.headless = headless

    def submit(self, solicitudes: list[Solicitud]) -> list[SubmissionResult]:
        """Envía todas las solicitudes al formulario web."""
        results: list[SubmissionResult] = []

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=self.headless)
            page = browser.new_page()

            for sol in solicitudes:
                try:
                    page.goto(self.form_url, wait_until="networkidle")
                    self._fill_form(page, sol)
                    page.click("button[type=submit], input[type=submit]")
                    page.wait_for_load_state("networkidle")
                    results.append(SubmissionResult(
                        identificador=sol.identificador,
                        resultado="exitoso",
                        error=None,
                    ))
                except Exception as e:
                    results.append(SubmissionResult(
                        identificador=sol.identificador,
                        resultado="fallido",
                        error=str(e),
                    ))

            browser.close()

        return results

    def _fill_form(self, page, sol: Solicitud) -> None:
        """Llena el formulario con los datos de la solicitud."""
        p = sol.persona

        page.fill("input[name='first_name'], input[id='first_name']", p.first_name)
        page.fill("input[name='last_name'], input[id='last_name']", p.last_name)
        page.fill("input[name='company_name'], input[id='company_name']", p.company_name)
        page.fill("input[name='role_in_company'], input[id='role_in_company']", p.role_in_company)
        page.fill("input[name='address'], input[id='address']", p.address)
        page.fill("input[name='email'], input[id='email']", p.email)
        page.fill("input[name='phone_number'], input[id='phone_number']", p.phone_number)
        page.fill("input[name='tipo_solicitud'], input[id='tipo_solicitud']", sol.tipo_solicitud)
        page.fill("input[name='fecha'], input[id='fecha']", sol.fecha.strftime("%Y/%m/%d"))
        page.fill("input[name='prioridad'], input[id='prioridad']", sol.prioridad)
        page.fill("input[name='identificador'], input[id='identificador']", sol.identificador)
        page.fill("input[name='descripcion'], input[id='descripcion']", sol.descripcion)
        page.fill("input[name='estado'], input[id='estado']", sol.estado)