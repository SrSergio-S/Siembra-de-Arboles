"""Acceso a datos de la tabla ``zonas``."""

from __future__ import annotations

from typing import Any

from app.models.zona import Zona
from app.repositories.repositorio_base import RepositorioBase


class ZonaRepository(RepositorioBase[Zona]):
    """Operaciones de base de datos para las zonas de siembra."""

    TABLA = "zonas"
    COLUMNAS = ("nombre", "municipio", "latitud", "longitud", "descripcion")

    def listar_por_municipio(self, municipio: str) -> list[Zona]:
        """Devuelve las zonas de un municipio, ordenadas por nombre."""
        return self._consultar(
            "SELECT * FROM zonas WHERE municipio = %s ORDER BY nombre", (municipio,)
        )

    def _a_modelo(self, fila: dict[str, Any]) -> Zona:
        return Zona(
            id=fila["id"],
            nombre=fila["nombre"],
            municipio=fila["municipio"],
            latitud=self._a_float(fila["latitud"]),
            longitud=self._a_float(fila["longitud"]),
            descripcion=fila["descripcion"],
        )

    def _a_fila(self, entidad: Zona) -> dict[str, Any]:
        return {
            "nombre": entidad.nombre,
            "municipio": entidad.municipio,
            "latitud": entidad.latitud,
            "longitud": entidad.longitud,
            "descripcion": entidad.descripcion,
        }
