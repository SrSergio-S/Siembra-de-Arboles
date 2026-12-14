"""Dependencias que FastAPI inyecta en las rutas.

Ejemplo de uso en una ruta::

    @router.get("/yo")
    def yo(usuario: UsuarioActual) -> UsuarioSalida: ...

FastAPI se encarga de leer el token, validar la sesión y entregar el
``Usuario`` ya cargado de la base de datos.
"""

from __future__ import annotations

from typing import Annotated

from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.api.tokens import GestorTokens
from app.contenedor import Contenedor
from app.exceptions import ErrorAutenticacion, ErrorPermiso
from app.models import Usuario

# auto_error=False para responder con nuestro propio mensaje en español.
_esquema_bearer = HTTPBearer(auto_error=False)


def obtener_contenedor(request: Request) -> Contenedor:
    """Devuelve el contenedor de servicios creado al iniciar la API."""
    return request.app.state.contenedor


def obtener_tokens(request: Request) -> GestorTokens:
    """Devuelve el gestor de tokens creado al iniciar la API."""
    return request.app.state.tokens


Servicios = Annotated[Contenedor, Depends(obtener_contenedor)]
Tokens = Annotated[GestorTokens, Depends(obtener_tokens)]


def obtener_usuario_actual(
    servicios: Servicios,
    tokens: Tokens,
    credenciales: Annotated[HTTPAuthorizationCredentials | None, Depends(_esquema_bearer)],
) -> Usuario:
    """Valida el token ``Bearer`` y devuelve el usuario que hace la petición."""
    if credenciales is None:
        raise ErrorAutenticacion("Debe iniciar sesión.")
    usuario_id = tokens.leer_usuario_id(credenciales.credentials)
    return servicios.auth.obtener_usuario(usuario_id)


UsuarioActual = Annotated[Usuario, Depends(obtener_usuario_actual)]


def obtener_admin_actual(usuario: UsuarioActual) -> Usuario:
    """Igual que ``obtener_usuario_actual`` pero exige rol de administrador."""
    if not usuario.es_admin:
        raise ErrorPermiso("Esta acción solo la puede realizar un administrador.")
    return usuario


AdminActual = Annotated[Usuario, Depends(obtener_admin_actual)]
