"""Clase padre de todos los repositorios.

Patrón Repository: los repositorios son el ÚNICO lugar del proyecto que
tiene consultas SQL. Los servicios piden y guardan objetos sin saber
cómo se guardan.
"""

from abc import ABC, abstractmethod
from decimal import Decimal

from app.database.conexion import ConexionMySQL


class RepositorioBase(ABC):
    """Código común a todos los repositorios."""

    def __init__(self, conexion: ConexionMySQL):
        self._conexion = conexion

    @abstractmethod
    def _a_modelo(self, fila: dict):
        """Convierte una fila de MySQL en un objeto. Cada hijo lo implementa."""

    def _buscar_varios(self, sql: str, parametros: tuple = ()) -> list:
        """Ejecuta un SELECT y devuelve una lista de objetos."""
        filas = self._conexion.consultar(sql, parametros)
        return [self._a_modelo(fila) for fila in filas]

    def _buscar_uno(self, sql: str, parametros: tuple = ()):
        """Ejecuta un SELECT y devuelve el primer objeto, o None si no hay."""
        resultados = self._buscar_varios(sql, parametros)
        return resultados[0] if resultados else None

    @staticmethod
    def _a_float(valor: Decimal | None) -> float | None:
        """MySQL devuelve las columnas DECIMAL como Decimal; se pasan a float."""
        return float(valor) if valor is not None else None
