"""Entidad Usuario."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime

from app.models.entidad_base import EntidadBase
from app.models.enums import Rol


@dataclass(kw_only=True)
class Usuario(EntidadBase):
    """Persona que usa la aplicación (administrador o voluntario).

    Attributes:
        nombre: Nombre completo.
        correo: Correo electrónico (único), usado para iniciar sesión.
        contrasena_hash: Hash de la contraseña; nunca la contraseña real.
        rol: Permisos del usuario dentro de la app.
        creado_en: Fecha de registro (la asigna MySQL).
    """

    nombre: str
    correo: str
    contrasena_hash: str = field(repr=False)  # Evita mostrarlo en logs.
    rol: Rol = Rol.VOLUNTARIO
    creado_en: datetime | None = None

    @property
    def es_admin(self) -> bool:
        """``True`` si el usuario tiene permisos de administrador."""
        return self.rol is Rol.ADMIN
