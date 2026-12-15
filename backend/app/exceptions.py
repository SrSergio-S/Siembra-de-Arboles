"""Errores propios de la aplicación.

Todos heredan de SiembraError. La API los convierte en respuestas HTTP
con el mensaje en español (ver app/api/errores.py).
"""


class SiembraError(Exception):
    """Clase base de todos los errores de la app."""


class ErrorConfiguracion(SiembraError):
    """Falta un dato en el archivo .env"""


class ErrorBaseDatos(SiembraError):
    """No se pudo conectar o ejecutar una consulta en MySQL."""


class ErrorValidacion(SiembraError):
    """Los datos no cumplen las reglas del negocio."""


class ErrorNoEncontrado(SiembraError):
    """El registro buscado no existe."""


class ErrorDuplicado(SiembraError):
    """El registro ya existe (por ejemplo, un correo repetido)."""


class ErrorAutenticacion(SiembraError):
    """Correo o contraseña incorrectos, o sesión vencida."""


class ErrorPermiso(SiembraError):
    """El usuario no tiene permiso para hacer la acción."""
