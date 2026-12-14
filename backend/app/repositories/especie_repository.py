"""Acceso a datos de la tabla ``especies``."""

from __future__ import annotations

from typing import Any

from app.models.especie import Especie
from app.repositories.repositorio_base import RepositorioBase


class EspecieRepository(RepositorioBase[Especie]):
    """Operaciones de base de datos para el catálogo de especies."""

    TABLA = "especies"
    COLUMNAS = ("nombre_comun", "nombre_cientifico", "descripcion", "altura_maxima_m")

    def buscar_por_nombre(self, texto: str) -> list[Especie]:
        """Busca especies cuyo nombre común o científico contenga ``texto``."""
        patron = f"%{texto}%"
        return self._consultar(
            "SELECT * FROM especies "
            "WHERE nombre_comun LIKE %s OR nombre_cientifico LIKE %s "
            "ORDER BY nombre_comun",
            (patron, patron),
        )

    def _a_modelo(self, fila: dict[str, Any]) -> Especie:
        return Especie(
            id=fila["id"],
            nombre_comun=fila["nombre_comun"],
            nombre_cientifico=fila["nombre_cientifico"],
            descripcion=fila["descripcion"],
            altura_maxima_m=self._a_float(fila["altura_maxima_m"]),
        )

    def _a_fila(self, entidad: Especie) -> dict[str, Any]:
        return {
            "nombre_comun": entidad.nombre_comun,
            "nombre_cientifico": entidad.nombre_cientifico,
            "descripcion": entidad.descripcion,
            "altura_maxima_m": entidad.altura_maxima_m,
        }
