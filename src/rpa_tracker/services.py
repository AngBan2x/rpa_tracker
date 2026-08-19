"""Lógica de negocio: validación, deduplicación y clasificación."""

from .models import Solicitud


def validate(df) -> tuple[list[Solicitud], list[dict]]:
    """Valida cada fila del DataFrame convirtiendo a Solicitud.

    Returns:
        (validos, errores) donde errores contiene dict con fila original y error
    """
    validos: list[Solicitud] = []
    errores: list[dict] = []

    for idx, row in df.iterrows():
        row_dict = row.to_dict()
        try:
            solicitud = Solicitud.from_row(row_dict)
            validos.append(solicitud)
        except Exception as e:
            errores.append({
                "fila": int(idx) + 2,
                "datos": row_dict,
                "error": str(e),
            })

    return validos, errores


def deduplicate(
    validos: list[Solicitud], key: str = "email"
) -> tuple[list[Solicitud], list[Solicitud]]:
    """Elimina solicitudes duplicadas por clave (default: email).

    Mantiene la primera ocurrencia, el resto va a duplicados.
    """
    vistos: set[str] = set()
    unicos: list[Solicitud] = []
    duplicados: list[Solicitud] = []

    for sol in validos:
        key_value = getattr(sol.persona, key, None)
        if key_value and key_value not in vistos:
            vistos.add(key_value)
            unicos.append(sol)
        else:
            duplicados.append(sol)

    return unicos, duplicados


def classify(unicos: list[Solicitud], by: str = "tipo_solicitud") -> dict[str, list[Solicitud]]:
    """Agrupa solicitudes por campo especificado."""
    grupos: dict[str, list[Solicitud]] = {}
    for sol in unicos:
        grupo_key = getattr(sol, by, "sin_clasificar")
        grupos.setdefault(grupo_key, []).append(sol)
    return grupos