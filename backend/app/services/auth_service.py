from app.exceptions import ErrorAutenticacion, ErrorDuplicado
from app.models.enums import Rol
from app.models.usuario import Usuario
from app.repositories.usuario_repository import UsuarioRepository
from app.utils.seguridad import GestorContrasenas
from app.utils.validaciones import Validador


class AuthService:
    """Registro e inicio de sesión de usuarios."""

    def __init__(self, usuarios: UsuarioRepository, contrasenas: GestorContrasenas):
        self._usuarios = usuarios
        self._contrasenas = contrasenas

    def registrar(
        self, nombre: str, correo: str, contrasena: str, rol: Rol = Rol.VOLUNTARIO
    ) -> Usuario:
        """Crea una cuenta nueva. El correo no se puede repetir."""
        nombre = Validador.texto_obligatorio(nombre, "nombre", maximo=100)
        correo = Validador.correo(correo)
        contrasena = Validador.contrasena(contrasena)

        if self._usuarios.buscar_por_correo(correo):
            raise ErrorDuplicado("Ya existe una cuenta con ese correo.")

        usuario = Usuario(
            nombre=nombre,
            correo=correo,
            contrasena_hash=self._contrasenas.hashear(contrasena),
            rol=rol,
        )
        return self._usuarios.insertar(usuario)

    def iniciar_sesion(self, correo: str, contrasena: str) -> Usuario:
        """Devuelve el usuario si el correo y la contraseña son correctos."""
        usuario = self._usuarios.buscar_por_correo((correo or "").strip().lower())
        # Se da el mismo mensaje en ambos casos para no revelar qué correos existen.
        if usuario is None or not self._contrasenas.verificar(
            contrasena or "", usuario.contrasena_hash
        ):
            raise ErrorAutenticacion("Correo o contraseña incorrectos.")
        return usuario

    def obtener_usuario(self, usuario_id: int) -> Usuario:
        """Busca al usuario dueño de un token de sesión."""
        usuario = self._usuarios.obtener_por_id(usuario_id)
        if usuario is None:
            raise ErrorAutenticacion("Sesión no válida. Inicie sesión de nuevo.")
        return usuario
