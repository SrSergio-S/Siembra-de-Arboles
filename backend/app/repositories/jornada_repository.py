"""Acceso a datos de la tabla ``jornadas``."""

from __future__ import annotations

from datetime import date
from typing import Any

from app.models.jornada import Jornada
from app.repositories.repositorio_base import RepositorioBase


class JornadaRepository(RepositorioBase[Jornada]):
    """Operaciones de base de datos para las jornadas de siembra."""

    TABLA = "jornadas"
    COLUMNAS = ("nombre", "fecha", "zona_id", "responsable_id", "descripcion")

    def listar_desde(self, fecha: date) -> list[Jornada]:
        """Jornadas programadas a partir de ``fecha`` (la más cercana primero)."""
        return self._consultar("SELECT * FROM jornadas WHERE fecha >= %s ORDER BY fecha", (fecha,))

    def _a_modelo(self, fila: dict[str, Any]) -> Jornada:
        return Jornada(
            id=fila["id"],
            nombre=fila["nombre"],
            fecha=fila["fecha"],
            zona_id=fila["zona_id"],
            responsable_id=fila["responsable_id"],
            descripcion=fila["descripcion"],
        )

    def _a_fila(self, entidad: Jornada) -> dict[str, Any]:
        return {
            "nombre": entidad.nombre,
            "fecha": entidad.fecha,
            "zona_id": entidad.zona_id,
            "responsable_id": entidad.responsable_id,
            "descripcion": entidad.descripcion,
        }
