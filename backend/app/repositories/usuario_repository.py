"""Acceso a datos de la tabla ``usuarios``."""

from __future__ import annotations

from typing import Any

from app.models.enums import Rol
from app.models.usuario import Usuario
from app.repositories.repositorio_base import RepositorioBase


class UsuarioRepository(RepositorioBase[Usuario]):
    """Operaciones de base de datos para los usuarios."""

    TABLA = "usuarios"
    COLUMNAS = ("nombre", "correo", "contrasena_hash", "rol")

    def buscar_por_correo(self, correo: str) -> Usuario | None:
        """Busca un usuario por su correo (para iniciar sesión)."""
        return self._consultar_uno("SELECT * FROM usuarios WHERE correo = %s", (correo,))

    def _a_modelo(self, fila: dict[str, Any]) -> Usuario:
        return Usuario(
            id=fila["id"],
            nombre=fila["nombre"],
            correo=fila["correo"],
            contrasena_hash=fila["contrasena_hash"],
            rol=Rol(fila["rol"]),
            creado_en=fila.get("creado_en"),
        )

    def _a_fila(self, entidad: Usuario) -> dict[str, Any]:
        return {
            "nombre": entidad.nombre,
            "correo": entidad.correo,
            "contrasena_hash": entidad.contrasena_hash,
            "rol": entidad.rol.value,
        }
