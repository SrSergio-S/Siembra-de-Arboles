"""Entidad Especie."""

from __future__ import annotations

from dataclasses import dataclass

from app.models.entidad_base import EntidadBase


@dataclass(kw_only=True)
class Especie(EntidadBase):
    """Especie de árbol que se puede sembrar.

    Attributes:
        nombre_comun: Nombre popular (único), p. ej. "Ceiba".
        nombre_cientifico: Nombre en latín, p. ej. "Ceiba pentandra".
        descripcion: Información adicional de la especie.
        altura_maxima_m: Altura máxima que alcanza, en metros.
    """

    nombre_comun: str
    nombre_cientifico: str | None = None
    descripcion: str | None = None
    altura_maxima_m: float | None = None
