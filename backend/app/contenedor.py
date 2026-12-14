"""Contenedor de dependencias (*composition root*).

Es el ÚNICO lugar donde se crean los objetos y se conectan entre sí.
La interfaz gráfica solo necesita hacer::

    contenedor = Contenedor.desde_entorno()
    usuario = contenedor.auth.iniciar_sesion(correo, contrasena)

Ventaja: las clases no crean sus propias dependencias, así se pueden
probar con repositorios falsos (ver carpeta ``tests``).
"""

from __future__ import annotations

from app.config.settings import ConfiguracionBD
from app.database.conexion import ConexionMySQL
from app.repositories import (
    ArbolRepository,
    EspecieRepository,
    JornadaRepository,
    SeguimientoRepository,
    UsuarioRepository,
    ZonaRepository,
)
from app.services import ArbolService, AuthService, CatalogoService, JornadaService
from app.utils.seguridad import GestorContrasenas


class Contenedor:
    """Crea y expone todos los servicios de la aplicación."""

    def __init__(self, configuracion: ConfiguracionBD) -> None:
        self.conexion = ConexionMySQL(configuracion)

        # Repositorios (comparten la misma conexión / pool).
        usuarios = UsuarioRepository(self.conexion)
        especies = EspecieRepository(self.conexion)
        zonas = ZonaRepository(self.conexion)
        jornadas = JornadaRepository(self.conexion)
        arboles = ArbolRepository(self.conexion)
        seguimientos = SeguimientoRepository(self.conexion)

        # Servicios que usará la interfaz gráfica.
        self.auth = AuthService(usuarios, GestorContrasenas())
        self.catalogo = CatalogoService(especies, zonas)
        self.jornadas = JornadaService(jornadas, zonas)
        self.arboles = ArbolService(arboles, seguimientos, especies, zonas, jornadas)

    @classmethod
    def desde_entorno(cls) -> Contenedor:
        """Crea el contenedor leyendo la configuración del archivo ``.env``."""
        return cls(ConfiguracionBD.desde_entorno())
