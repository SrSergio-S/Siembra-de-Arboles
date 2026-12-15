"""Convierte los errores de la app en respuestas HTTP con mensaje en español."""

from fastapi import FastAPI, Request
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

# Código HTTP de cada tipo de error
CODIGOS_HTTP = {
    ErrorValidacion: 400,
    ErrorAutenticacion: 401,
    ErrorPermiso: 403,
    ErrorNoEncontrado: 404,
    ErrorDuplicado: 409,
    ErrorBaseDatos: 503,
}


def registrar_errores(app: FastAPI):
    @app.exception_handler(SiembraError)
    async def error_de_la_app(request: Request, error: SiembraError):
        codigo = CODIGOS_HTTP.get(type(error), 500)
        return JSONResponse(status_code=codigo, content={"detalle": str(error)})

    @app.exception_handler(RequestValidationError)
    async def datos_invalidos(request: Request, error: RequestValidationError):
        """El JSON recibido no tiene el formato esperado."""
        primero = error.errors()[0]
        campo = ".".join(str(parte) for parte in primero["loc"] if parte != "body")
        return JSONResponse(
            status_code=422,
            content={"detalle": f"Dato inválido en '{campo}': {primero['msg']}"},
        )
