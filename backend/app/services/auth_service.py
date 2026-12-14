"""Registro e inicio de sesión de usuarios."""

from __future__ import annotations

from app.exceptions import ErrorAutenticacion, ErrorDuplicado
from app.models.enums import Rol
from app.models.usuario import Usuario
from app.repositories.usuario_repository import UsuarioRepository
from app.utils.seguridad import GestorContrasenas
from app.utils.validaciones import Validador


class AuthService:
    """Reglas de negocio para la autenticación de usuarios."""

    def __init__(
        self,
        usuarios: UsuarioRepository,
        gestor_contrasenas: GestorContrasenas,
    ) -> None:
        """Recibe sus dependencias ya construidas (inyección de dependencias)."""
        self._usuarios = usuarios
        self._gestor = gestor_contrasenas

    def registrar(
        self,
        nombre: str,
        correo: str,
        contrasena: str,
        rol: Rol = Rol.VOLUNTARIO,
    ) -> Usuario:
        """Crea una cuenta nueva.

        Raises:
            ErrorValidacion: Datos incompletos o con formato inválido.
            ErrorDuplicado: Ya existe una cuenta con ese correo.
        """
        nombre = Validador.texto_obligatorio(nombre, "nombre", maximo=100)
        correo = Validador.correo(correo)
        contrasena = Validador.contrasena(contrasena)

        if self._usuarios.buscar_por_correo(correo) is not None:
            raise ErrorDuplicado("Ya existe una cuenta registrada con ese correo.")

        usuario = Usuario(
            nombre=nombre,
            correo=correo,
            contrasena_hash=self._gestor.hashear(contrasena),
            rol=rol,
        )
        return self._usuarios.insertar(usuario)

    def obtener_usuario(self, usuario_id: int) -> Usuario:
        """Devuelve el usuario dueño de una sesión (token).

        Raises:
            ErrorAutenticacion: Si el usuario ya no existe.
        """
        usuario = self._usuarios.obtener_por_id(usuario_id)
        if usuario is None:
            raise ErrorAutenticacion("La sesión no es válida. Inicie sesión de nuevo.")
        return usuario

    def iniciar_sesion(self, correo: str, contrasena: str) -> Usuario:
        """Devuelve el usuario si el correo y la contraseña son correctos.

        Por seguridad el mensaje de error es el mismo si el correo no
        existe o si la contraseña es incorrecta.

        Raises:
            ErrorAutenticacion: Credenciales incorrectas.
        """
        usuario = self._usuarios.buscar_por_correo((correo or "").strip().lower())
        if usuario is None or not self._gestor.verificar(contrasena or "", usuario.contrasena_hash):
            raise ErrorAutenticacion("Correo o contraseña incorrectos.")
        return usuario
