from fastapi import APIRouter, Depends

from app.api.dependencias import jornada_service, usuario_actual
from app.api.esquemas import JornadaEntrada, JornadaSalida
from app.models.usuario import Usuario

router = APIRouter(prefix="/jornadas", tags=["Jornadas"])


@router.get("", dependencies=[Depends(usuario_actual)])
def proximas() -> list[JornadaSalida]:
    return [JornadaSalida.model_validate(j) for j in jornada_service.listar_proximas()]


@router.post("", status_code=201)
def programar(
    datos: JornadaEntrada, usuario: Usuario = Depends(usuario_actual)
) -> JornadaSalida:
    """El servicio revisa que el usuario sea administrador."""
    jornada = jornada_service.programar(responsable=usuario, **datos.model_dump())
    return JornadaSalida.model_validate(jornada)
