"""Entidad Seguimiento (visita de control a un árbol)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from app.models.entidad_base import EntidadBase
from app.models.enums import EstadoArbol


@dataclass(kw_only=True)
class Seguimiento(EntidadBase):
    """Registro de una visita de control a un árbol sembrado.

    Attributes:
        arbol_id: Árbol revisado.
        usuario_id: Usuario que hizo la revisión.
        fecha: Día de la revisión.
        estado: Estado observado del árbol.
        altura_cm: Altura medida, en centímetros.
        observaciones: Comentarios (plagas, riego, etc.).
    """

    arbol_id: int
    usuario_id: int
    fecha: date
    estado: EstadoArbol
    altura_cm: float | None = None
    observaciones: str | None = None
