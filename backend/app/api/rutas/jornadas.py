"""Rutas de las jornadas de siembra."""

from __future__ import annotations

from fastapi import APIRouter, status

from app.api.dependencias import Servicios, UsuarioActual
from app.api.esquemas import ArbolSalida, JornadaEntrada, JornadaSalida

router = APIRouter(prefix="/jornadas", tags=["Jornadas"])


@router.get("")
def proximas(servicios: Servicios, _: UsuarioActual) -> list[JornadaSalida]:
    """Jornadas programadas desde hoy en adelante."""
    return [JornadaSalida.model_validate(j) for j in servicios.jornadas.listar_proximas()]


@router.post("", status_code=status.HTTP_201_CREATED)
def programar(datos: JornadaEntrada, servicios: Servicios, usuario: UsuarioActual) -> JornadaSalida:
    """Programa una jornada. El servicio verifica que el usuario sea administrador."""
    jornada = servicios.jornadas.programar(responsable=usuario, **datos.model_dump())
    return JornadaSalida.model_validate(jornada)


@router.get("/{jornada_id}/arboles")
def arboles_de_jornada(
    jornada_id: int, servicios: Servicios, _: UsuarioActual
) -> list[ArbolSalida]:
    """Árboles sembrados durante una jornada."""
    return [ArbolSalida.model_validate(a) for a in servicios.arboles.listar_por_jornada(jornada_id)]
