from app.models.enums import Rol
from app.models.usuario import Usuario
from app.repositories.repositorio_base import RepositorioBase


class UsuarioRepository(RepositorioBase):
    """Consultas de la tabla usuarios."""

    def insertar(self, usuario: Usuario) -> Usuario:
        usuario.id = self._conexion.ejecutar(
            "INSERT INTO usuarios (nombre, correo, contrasena_hash, rol) VALUES (%s, %s, %s, %s)",
            (
                usuario.nombre,
                usuario.correo,
                usuario.contrasena_hash,
                usuario.rol.value,
            ),
        )
        return usuario

    def obtener_por_id(self, usuario_id: int) -> Usuario | None:
        return self._buscar_uno("SELECT * FROM usuarios WHERE id = %s", (usuario_id,))

    def buscar_por_correo(self, correo: str) -> Usuario | None:
        return self._buscar_uno("SELECT * FROM usuarios WHERE correo = %s", (correo,))

    def _a_modelo(self, fila: dict) -> Usuario:
        return Usuario(
            id=fila["id"],
            nombre=fila["nombre"],
            correo=fila["correo"],
            contrasena_hash=fila["contrasena_hash"],
            rol=Rol(fila["rol"]),
            creado_en=fila["creado_en"],
        )
