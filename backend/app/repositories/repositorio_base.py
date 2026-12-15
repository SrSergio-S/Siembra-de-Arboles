"""Repositorio genérico con las operaciones CRUD comunes.

Patrón *Repository*: toda la comunicación con la base de datos pasa por
estas clases. Así los servicios y las pantallas nunca escriben SQL, y si
mañana se cambia de MySQL a otro motor solo se tocan los repositorios.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from decimal import Decimal
from typing import Any, ClassVar, Generic, TypeVar

from app.database.conexion import ConexionMySQL
from app.models.entidad_base import EntidadBase

T = TypeVar("T", bound=EntidadBase)


class RepositorioBase(ABC, Generic[T]):
    """Implementa insertar, actualizar, obtener, listar y eliminar.

    Cada subclase solo debe definir:

    * ``TABLA``: nombre de la tabla en MySQL.
    * ``COLUMNAS``: columnas que se escriben (sin ``id``).
    * ``_a_modelo``: cómo convertir una fila en un objeto.
    * ``_a_fila``: cómo convertir un objeto en un diccionario de valores.

    Nota de seguridad: ``TABLA`` y ``COLUMNAS`` son constantes escritas
    por el programador, por eso pueden ir dentro del texto SQL. Los
    VALORES que vienen del usuario siempre se envían como parámetros
    (``%(nombre)s``), lo que evita la inyección SQL.
    """

    TABLA: ClassVar[str]
    COLUMNAS: ClassVar[tuple[str, ...]]

    def __init__(self, conexion: ConexionMySQL) -> None:
        """Recibe la conexión compartida (inyección de dependencias)."""
        self._conexion = conexion

    # ------------------------------------------------------------------
    # Métodos que cada subclase debe implementar
    # ------------------------------------------------------------------
    @abstractmethod
    def _a_modelo(self, fila: dict[str, Any]) -> T:
        """Convierte una fila de MySQL en una entidad."""

    @abstractmethod
    def _a_fila(self, entidad: T) -> dict[str, Any]:
        """Convierte una entidad en un diccionario ``{columna: valor}``."""

    # ------------------------------------------------------------------
    # Operaciones CRUD
    # ------------------------------------------------------------------
    def insertar(self, entidad: T) -> T:
        """Guarda una entidad nueva y le asigna el ``id`` generado."""
        columnas = ", ".join(self.COLUMNAS)
        marcadores = ", ".join(f"%({col})s" for col in self.COLUMNAS)
        sql = f"INSERT INTO {self.TABLA} ({columnas}) VALUES ({marcadores})"

        with self._conexion.cursor(confirmar=True) as cursor:
            cursor.execute(sql, self._a_fila(entidad))
            entidad.id = cursor.lastrowid
        return entidad

    def actualizar(self, entidad: T) -> bool:
        """Actualiza una entidad existente. Devuelve ``True`` si existía."""
        asignaciones = ", ".join(f"{col} = %({col})s" for col in self.COLUMNAS)
        sql = f"UPDATE {self.TABLA} SET {asignaciones} WHERE id = %(id)s"
        parametros = {**self._a_fila(entidad), "id": entidad.id}

        with self._conexion.cursor(confirmar=True) as cursor:
            cursor.execute(sql, parametros)
            # MySQL cuenta como 0 las filas sin cambios; por eso se
            # comprueba la existencia aparte si rowcount es 0.
            if cursor.rowcount > 0:
                return True
        return self.obtener_por_id(entidad.id) is not None

    def obtener_por_id(self, id_entidad: int) -> T | None:
        """Busca una entidad por su ``id``. Devuelve ``None`` si no existe."""
        return self._consultar_uno(f"SELECT * FROM {self.TABLA} WHERE id = %s", (id_entidad,))

    def listar(self, limite: int = 100, desplazamiento: int = 0) -> list[T]:
        """Lista entidades con paginación (``limite`` filas desde ``desplazamiento``)."""
        return self._consultar(
            f"SELECT * FROM {self.TABLA} ORDER BY id LIMIT %s OFFSET %s",
            (limite, desplazamiento),
        )

    def eliminar(self, id_entidad: int) -> bool:
        """Elimina una entidad. Devuelve ``True`` si se borró alguna fila."""
        with self._conexion.cursor(confirmar=True) as cursor:
            cursor.execute(f"DELETE FROM {self.TABLA} WHERE id = %s", (id_entidad,))
            return cursor.rowcount > 0

    # ------------------------------------------------------------------
    # Utilidades para las subclases
    # ------------------------------------------------------------------
    def _consultar(self, sql: str, parametros: tuple | dict = ()) -> list[T]:
        """Ejecuta un SELECT y devuelve la lista de entidades."""
        with self._conexion.cursor() as cursor:
            cursor.execute(sql, parametros)
            return [self._a_modelo(fila) for fila in cursor.fetchall()]

    def _consultar_uno(self, sql: str, parametros: tuple | dict = ()) -> T | None:
        """Ejecuta un SELECT y devuelve la primera entidad o ``None``."""
        resultados = self._consultar(sql, parametros)
        return resultados[0] if resultados else None

    @staticmethod
    def _a_float(valor: Decimal | float | None) -> float | None:
        """MySQL devuelve las columnas DECIMAL como ``Decimal``; se pasan a ``float``."""
        return float(valor) if valor is not None else None
