"""Excepciones propias de la aplicación.

Tener una jerarquía propia permite que la interfaz gráfica capture
``SiembraError`` y muestre un mensaje amigable, sin conocer detalles
de MySQL ni de la lógica interna.
"""


class SiembraError(Exception):
    """Excepción base de la que heredan todos los errores de la app."""


class ErrorConfiguracion(SiembraError):
    """Falta una variable de configuración o tiene un valor inválido."""


class ErrorBaseDatos(SiembraError):
    """Fallo al conectarse o al ejecutar una consulta en MySQL."""


class ErrorValidacion(SiembraError):
    """Los datos ingresados no cumplen las reglas del negocio."""


class ErrorNoEncontrado(SiembraError):
    """El registro solicitado no existe en la base de datos."""


class ErrorDuplicado(SiembraError):
    """Se intentó crear un registro que ya existe (p. ej. un correo)."""


class ErrorAutenticacion(SiembraError):
    """Correo o contraseña incorrectos, o sesión (token) inválida."""


class ErrorPermiso(SiembraError):
    """El usuario no tiene permisos para realizar la acción."""
