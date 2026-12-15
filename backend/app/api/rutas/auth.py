from fastapi import APIRouter, Depends

from app.api.dependencias import auth_service, tokens, usuario_actual
from app.api.esquemas import LoginEntrada, RegistroEntrada, SesionSalida, UsuarioSalida
from app.models.usuario import Usuario

router = APIRouter(prefix="/auth", tags=["Autenticación"])


def crear_sesion(usuario: Usuario) -> SesionSalida:
    return SesionSalida(
        token=tokens.crear(usuario.id), usuario=UsuarioSalida.model_validate(usuario)
    )


@router.post("/registro", status_code=201)
def registrar(datos: RegistroEntrada) -> SesionSalida:
    """Crea una cuenta de voluntario y deja la sesión iniciada."""
    usuario = auth_service.registrar(datos.nombre, datos.correo, datos.contrasena)
    return crear_sesion(usuario)


@router.post("/login")
def iniciar_sesion(datos: LoginEntrada) -> SesionSalida:
    usuario = auth_service.iniciar_sesion(datos.correo, datos.contrasena)
    return crear_sesion(usuario)


@router.get("/yo")
def perfil(usuario: Usuario = Depends(usuario_actual)) -> UsuarioSalida:
    """Datos del usuario que tiene la sesión iniciada."""
    return UsuarioSalida.model_validate(usuario)
