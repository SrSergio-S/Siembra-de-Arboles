"""Entidad Jornada de siembra."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from app.models.entidad_base import EntidadBase


@dataclass(kw_only=True)
class Jornada(EntidadBase):
    """Evento organizado de siembra en una zona y fecha determinadas.

    Attributes:
        nombre: Nombre del evento, p. ej. "Siembra día del árbol".
        fecha: Día en que se realiza.
        zona_id: Zona donde se realiza.
        responsable_id: Usuario que organiza la jornada.
        descripcion: Información para los voluntarios.
    """

    nombre: str
    fecha: date
    zona_id: int
    responsable_id: int
    descripcion: str | None = None
