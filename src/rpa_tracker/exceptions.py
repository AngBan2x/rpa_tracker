"""Excepciones personalizadas del bot.

Define una excepción base BotException.
Hereda: FileReadError, ValidationFailedError, SubmissionError.
"""


class BotException(Exception):
    """Base exception del bot."""
    pass


class FileReadError(BotException):
    """Error al leer archivo de entrada."""
    pass


class ValidationFailedError(BotException):
    """Error de validación de datos."""
    pass


class SubmissionError(BotException):
    """Error al enviar solicitud al formulario web."""
    pass