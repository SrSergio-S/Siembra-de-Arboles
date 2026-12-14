"""Convierte las excepciones de la aplicación en respuestas HTTP.

Así las rutas no necesitan ``try/except``: si un servicio lanza
``ErrorValidacion``, el cliente recibe un 400 con el mensaje del error.
"""

from __future__ import annotations

import logging

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.exceptions import (
    ErrorAutenticacion,
    ErrorBaseDatos,
    ErrorDuplicado,
    ErrorNoEncontrado,
    ErrorPermiso,
    ErrorValidacion,
    SiembraError,
)

logger = logging.getLogger(__name__)

# Código HTTP que corresponde a cada excepción del dominio.
CODIGOS_HTTP: dict[type[SiembraError], int] = {
    ErrorValidacion: status.HTTP_400_BAD_REQUEST,
    ErrorAutenticacion: status.HTTP_401_UNAUTHORIZED,
    ErrorPermiso: status.HTTP_403_FORBIDDEN,
    ErrorNoEncontrado: status.HTTP_404_NOT_FOUND,
    ErrorDuplicado: status.HTTP_409_CONFLICT,
    ErrorBaseDatos: status.HTTP_503_SERVICE_UNAVAILABLE,
}


def registrar_manejadores(app: FastAPI) -> None:
    """Registra los manejadores de errores en la aplicación FastAPI."""

    @app.exception_handler(SiembraError)
    async def manejar_error_app(_: Request, error: SiembraError) -> JSONResponse:
        codigo = next(
            (c for tipo, c in CODIGOS_HTTP.items() if isinstance(error, tipo)),
            status.HTTP_500_INTERNAL_SERVER_ERROR,
        )
        return JSONResponse(status_code=codigo, content={"detalle": str(error)})

    @app.exception_handler(RequestValidationError)
    async def manejar_json_invalido(_: Request, error: RequestValidationError) -> JSONResponse:
        """El JSON no tiene el formato esperado (falta un campo, tipo incorrecto...)."""
        primero = error.errors()[0]
        campo = ".".join(str(p) for p in primero["loc"] if p != "body")
        return JSONResponse(
            status_code=422,  # Datos con formato inválido.
            content={"detalle": f"Dato inválido en '{campo}': {primero['msg']}"},
        )

    @app.exception_handler(Exception)
    async def manejar_inesperado(_: Request, error: Exception) -> JSONResponse:
        """Nunca se muestran detalles internos al cliente; se registran en el log."""
        logger.exception("Error inesperado: %s", error)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"detalle": "Ocurrió un error inesperado en el servidor."},
        )
