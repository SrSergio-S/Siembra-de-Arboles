"""Acceso a datos de la tabla ``seguimientos``."""

from __future__ import annotations

from typing import Any

from app.models.enums import EstadoArbol
from app.models.seguimiento import Seguimiento
from app.repositories.repositorio_base import RepositorioBase


class SeguimientoRepository(RepositorioBase[Seguimiento]):
    """Operaciones de base de datos para el historial de seguimiento."""

    TABLA = "seguimientos"
    COLUMNAS = ("arbol_id", "usuario_id", "fecha", "estado", "altura_cm", "observaciones")

    def listar_por_arbol(self, arbol_id: int) -> list[Seguimiento]:
        """Historial de un árbol, del más reciente al más antiguo."""
        return self._consultar(
            "SELECT * FROM seguimientos WHERE arbol_id = %s ORDER BY fecha DESC, id DESC",
            (arbol_id,),
        )

    def registrar_y_actualizar_arbol(self, seguimiento: Seguimiento) -> Seguimiento:
        """Guarda el seguimiento y actualiza el estado del árbol.

        Ambas operaciones se hacen en UNA sola transacción: si falla una,
        no se guarda ninguna (el árbol nunca queda con un estado que no
        coincide con su historial).
        """
        columnas = ", ".join(self.COLUMNAS)
        marcadores = ", ".join(f"%({col})s" for col in self.COLUMNAS)

        with self._conexion.cursor(confirmar=True) as cursor:
            cursor.execute(
                f"INSERT INTO {self.TABLA} ({columnas}) VALUES ({marcadores})",
                self._a_fila(seguimiento),
            )
            seguimiento.id = cursor.lastrowid
            cursor.execute(
                "UPDATE arboles SET estado = %s WHERE id = %s",
                (seguimiento.estado.value, seguimiento.arbol_id),
            )
        return seguimiento

    def _a_modelo(self, fila: dict[str, Any]) -> Seguimiento:
        return Seguimiento(
            id=fila["id"],
            arbol_id=fila["arbol_id"],
            usuario_id=fila["usuario_id"],
            fecha=fila["fecha"],
            estado=EstadoArbol(fila["estado"]),
            altura_cm=self._a_float(fila["altura_cm"]),
            observaciones=fila["observaciones"],
        )

    def _a_fila(self, entidad: Seguimiento) -> dict[str, Any]:
        return {
            "arbol_id": entidad.arbol_id,
            "usuario_id": entidad.usuario_id,
            "fecha": entidad.fecha,
            "estado": entidad.estado.value,
            "altura_cm": entidad.altura_cm,
            "observaciones": entidad.observaciones,
        }
