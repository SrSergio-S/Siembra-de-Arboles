"""Aquí se crean los objetos que usa la API y se conectan entre sí.

Cada servicio recibe los repositorios que necesita (inyección de
dependencias), en lugar de crearlos por dentro.
"""

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.config.settings import Configuracion
from app.database.conexion import ConexionMySQL
from app.exceptions import ErrorAutenticacion, ErrorPermiso
from app.models.usuario import Usuario
from app.repositories.arbol_repository import ArbolRepository
from app.repositories.especie_repository import EspecieRepository
from app.repositories.jornada_repository import JornadaRepository
from app.repositories.seguimiento_repository import SeguimientoRepository
from app.repositories.usuario_repository import UsuarioRepository
from app.repositories.zona_repository import ZonaRepository
from app.services.arbol_service import ArbolService
from app.services.auth_service import AuthService
from app.services.catalogo_service import CatalogoService
from app.services.jornada_service import JornadaService
from app.utils.seguridad import GestorContrasenas, GestorTokens

configuracion = Configuracion()
conexion = ConexionMySQL(configuracion)

# Repositorios (todos usan la misma conexión)
usuarios = UsuarioRepository(conexion)
especies = EspecieRepository(conexion)
zonas = ZonaRepository(conexion)
jornadas = JornadaRepository(conexion)
arboles = ArbolRepository(conexion)
seguimientos = SeguimientoRepository(conexion)

# Servicios que usan las rutas
auth_service = AuthService(usuarios, GestorContrasenas())
catalogo_service = CatalogoService(especies, zonas)
jornada_service = JornadaService(jornadas, zonas)
arbol_service = ArbolService(arboles, seguimientos, especies, zonas, jornadas)
tokens = GestorTokens(configuracion.clave_secreta)


def usuario_actual(
    credenciales: HTTPAuthorizationCredentials | None = Depends(
        HTTPBearer(auto_error=False)
    ),
) -> Usuario:
    """Lee el token de la cabecera 'Authorization: Bearer ...' y devuelve el usuario."""
    if credenciales is None:
        raise ErrorAutenticacion("Debe iniciar sesión.")
    usuario_id = tokens.leer_usuario_id(credenciales.credentials)
    return auth_service.obtener_usuario(usuario_id)


def admin_actual(usuario: Usuario = Depends(usuario_actual)) -> Usuario:
    """Igual que usuario_actual, pero exige que sea administrador."""
    if not usuario.es_admin:
        raise ErrorPermiso("Esta acción solo la puede hacer un administrador.")
    return usuario
