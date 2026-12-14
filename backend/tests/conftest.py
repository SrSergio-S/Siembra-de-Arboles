"""Objetos compartidos (*fixtures*) por todas las pruebas."""

from __future__ import annotations

import pytest

from app.models import Rol, Usuario
from app.services import ArbolService, AuthService, CatalogoService, JornadaService
from app.utils.seguridad import GestorContrasenas
from tests.fakes import (
    ArbolRepositoryFalso,
    EspecieRepositoryFalso,
    JornadaRepositoryFalso,
    SeguimientoRepositoryFalso,
    UsuarioRepositoryFalso,
    ZonaRepositoryFalso,
)


@pytest.fixture
def gestor() -> GestorContrasenas:
    """Pocas iteraciones para que las pruebas sean rápidas."""
    return GestorContrasenas(iteraciones=1_000)


@pytest.fixture
def repos() -> dict:
    arboles = ArbolRepositoryFalso()
    return {
        "usuarios": UsuarioRepositoryFalso(),
        "especies": EspecieRepositoryFalso(),
        "zonas": ZonaRepositoryFalso(),
        "jornadas": JornadaRepositoryFalso(),
        "arboles": arboles,
        "seguimientos": SeguimientoRepositoryFalso(arboles),
    }


@pytest.fixture
def auth(repos, gestor) -> AuthService:
    return AuthService(repos["usuarios"], gestor)


@pytest.fixture
def catalogo(repos) -> CatalogoService:
    return CatalogoService(repos["especies"], repos["zonas"])


@pytest.fixture
def jornadas(repos) -> JornadaService:
    return JornadaService(repos["jornadas"], repos["zonas"])


@pytest.fixture
def arboles(repos) -> ArbolService:
    return ArbolService(
        repos["arboles"],
        repos["seguimientos"],
        repos["especies"],
        repos["zonas"],
        repos["jornadas"],
    )


@pytest.fixture
def admin() -> Usuario:
    return Usuario(id=1, nombre="Ana", correo="ana@ejemplo.com", contrasena_hash="x", rol=Rol.ADMIN)


@pytest.fixture
def voluntario() -> Usuario:
    return Usuario(id=2, nombre="Luis", correo="luis@ejemplo.com", contrasena_hash="x")
