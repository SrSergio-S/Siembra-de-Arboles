"""Entidad Zona."""

from __future__ import annotations

from dataclasses import dataclass

from app.models.entidad_base import EntidadBase


@dataclass(kw_only=True)
class Zona(EntidadBase):
    """Lugar geográfico donde se siembran árboles.

    Attributes:
        nombre: Nombre de la zona, p. ej. "Parque La Esperanza".
        municipio: Municipio o ciudad.
        latitud: Coordenada de referencia (entre -90 y 90).
        longitud: Coordenada de referencia (entre -180 y 180).
        descripcion: Detalles de acceso, tipo de suelo, etc.
    """

    nombre: str
    municipio: str
    latitud: float | None = None
    longitud: float | None = None
    descripcion: str | None = None
