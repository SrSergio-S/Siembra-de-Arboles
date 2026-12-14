"""Entidad Árbol."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from app.models.entidad_base import EntidadBase
from app.models.enums import EstadoArbol


@dataclass(kw_only=True)
class Arbol(EntidadBase):
    """Árbol sembrado, con su ubicación exacta y estado actual.

    Attributes:
        especie_id: Especie del árbol.
        zona_id: Zona donde se sembró.
        sembrado_por: Usuario que lo sembró.
        fecha_siembra: Día de la siembra.
        jornada_id: Jornada en la que se sembró (opcional).
        latitud: Ubicación GPS del árbol.
        longitud: Ubicación GPS del árbol.
        estado: Estado actual (se actualiza con cada seguimiento).
        notas: Observaciones libres.
    """

    especie_id: int
    zona_id: int
    sembrado_por: int
    fecha_siembra: date
    jornada_id: int | None = None
    latitud: float | None = None
    longitud: float | None = None
    estado: EstadoArbol = EstadoArbol.SEMBRADO
    notas: str | None = None

    @property
    def esta_vivo(self) -> bool:
        """``True`` mientras el árbol no haya sido marcado como muerto."""
        return self.estado is not EstadoArbol.MUERTO
