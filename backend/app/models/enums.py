from enum import Enum

# Se usan Enum en lugar de textos sueltos para evitar errores de escritura.
# Heredan de str para que su valor se guarde directo en MySQL.


class Rol(str, Enum):
    """Rol de un usuario dentro de la aplicación."""

    ADMIN = "admin"
    VOLUNTARIO = "voluntario"


class EstadoArbol(str, Enum):
    """Estado de salud de un árbol sembrado."""

    SEMBRADO = "sembrado"
    CRECIENDO = "creciendo"
    ENFERMO = "enfermo"
    MUERTO = "muerto"
