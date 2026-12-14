"""Clase base para todas las entidades del dominio."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(kw_only=True)
class EntidadBase:
    """Atributos comunes a todas las entidades.

    Attributes:
        id: Identificador en la base de datos. Es ``None`` mientras la
            entidad no se haya guardado.
    """

    id: int | None = None

    @property
    def es_nueva(self) -> bool:
        """Indica si la entidad todavía no se ha guardado en la base de datos."""
        return self.id is None
