"""Enumeraciones del dominio.

Se usan ``Enum`` en lugar de cadenas sueltas para evitar errores de
escritura ("creciendo" vs "Creciendo") y tener autocompletado en VS Code.
Heredan de ``str`` para que su valor se guarde directo en MySQL.
"""

from enum import Enum


class Rol(str, Enum):
    """Rol de un usuario dentro de la aplicación."""

    ADMIN = "admin"
    VOLUNTARIO = "voluntario"


class EstadoArbol(str, Enum):
    """Estado de salud / desarrollo de un árbol sembrado."""

    SEMBRADO = "sembrado"
    CRECIENDO = "creciendo"
    ENFERMO = "enfermo"
    MUERTO = "muerto"
