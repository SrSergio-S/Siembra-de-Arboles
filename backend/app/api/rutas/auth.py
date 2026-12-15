"""Rutas de registro, inicio de sesión y perfil."""

from __future__ import annotations

from fastapi import APIRouter, status

from app.api.dependencias import Servicios, Tokens, UsuarioActual
from app.api.esquemas import LoginEntrada, RegistroEntrada, SesionSalida, UsuarioSalida
from app.models import Usuario

router = APIRouter(prefix="/auth", tags=["Autenticación"])


def _crear_sesion(usuario: Usuario, tokens: Tokens) -> SesionSalida:
    """Arma la respuesta con el token y los datos públicos del usuario."""
    return SesionSalida(
        token=tokens.crear(usuario.id),
        usuario=UsuarioSalida.model_validate(usuario),
    )


@router.post("/registro", status_code=status.HTTP_201_CREATED)
def registrar(datos: RegistroEntrada, servicios: Servicios, tokens: Tokens) -> SesionSalida:
    """Crea una cuenta de voluntario y deja la sesión iniciada."""
    usuario = servicios.auth.registrar(datos.nombre, datos.correo, datos.contrasena)
    return _crear_sesion(usuario, tokens)


@router.post("/login")
def iniciar_sesion(datos: LoginEntrada, servicios: Servicios, tokens: Tokens) -> SesionSalida:
    """Valida correo y contraseña y entrega un token de sesión."""
    usuario = servicios.auth.iniciar_sesion(datos.correo, datos.contrasena)
    return _crear_sesion(usuario, tokens)


@router.get("/yo")
def perfil(usuario: UsuarioActual) -> UsuarioSalida:
    """Datos del usuario con sesión iniciada."""
    return UsuarioSalida.model_validate(usuario)
