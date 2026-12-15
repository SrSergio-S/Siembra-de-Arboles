"""Acceso a datos de la tabla ``arboles``."""

from __future__ import annotations

from typing import Any

from app.models.arbol import Arbol
from app.models.enums import EstadoArbol
from app.repositories.repositorio_base import RepositorioBase


class ArbolRepository(RepositorioBase[Arbol]):
    """Operaciones de base de datos para los árboles sembrados."""

    TABLA = "arboles"
    COLUMNAS = (
        "especie_id",
        "zona_id",
        "jornada_id",
        "sembrado_por",
        "fecha_siembra",
        "latitud",
        "longitud",
        "estado",
        "notas",
    )

    def listar_por_zona(self, zona_id: int) -> list[Arbol]:
        """Árboles sembrados en una zona (los más recientes primero)."""
        return self._consultar(
            "SELECT * FROM arboles WHERE zona_id = %s ORDER BY fecha_siembra DESC",
            (zona_id,),
        )

    def listar_por_jornada(self, jornada_id: int) -> list[Arbol]:
        """Árboles sembrados durante una jornada."""
        return self._consultar(
            "SELECT * FROM arboles WHERE jornada_id = %s ORDER BY id", (jornada_id,)
        )

    def actualizar_estado(self, arbol_id: int, estado: EstadoArbol) -> bool:
        """Cambia solo el estado de un árbol."""
        with self._conexion.cursor(confirmar=True) as cursor:
            cursor.execute(
                "UPDATE arboles SET estado = %s WHERE id = %s",
                (estado.value, arbol_id),
            )
            return cursor.rowcount > 0

    def contar_por_estado(self) -> dict[EstadoArbol, int]:
        """Cantidad de árboles en cada estado (para el panel de estadísticas)."""
        with self._conexion.cursor() as cursor:
            cursor.execute("SELECT estado, COUNT(*) AS total FROM arboles GROUP BY estado")
            conteo = {EstadoArbol(fila["estado"]): fila["total"] for fila in cursor.fetchall()}
        # Se incluyen los estados sin árboles con valor 0.
        return {estado: conteo.get(estado, 0) for estado in EstadoArbol}

    def _a_modelo(self, fila: dict[str, Any]) -> Arbol:
        return Arbol(
            id=fila["id"],
            especie_id=fila["especie_id"],
            zona_id=fila["zona_id"],
            jornada_id=fila["jornada_id"],
            sembrado_por=fila["sembrado_por"],
            fecha_siembra=fila["fecha_siembra"],
            latitud=self._a_float(fila["latitud"]),
            longitud=self._a_float(fila["longitud"]),
            estado=EstadoArbol(fila["estado"]),
            notas=fila["notas"],
        )

    def _a_fila(self, entidad: Arbol) -> dict[str, Any]:
        return {
            "especie_id": entidad.especie_id,
            "zona_id": entidad.zona_id,
            "jornada_id": entidad.jornada_id,
            "sembrado_por": entidad.sembrado_por,
            "fecha_siembra": entidad.fecha_siembra,
            "latitud": entidad.latitud,
            "longitud": entidad.longitud,
            "estado": entidad.estado.value,
            "notas": entidad.notas,
        }
