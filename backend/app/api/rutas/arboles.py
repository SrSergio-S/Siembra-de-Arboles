from fastapi import APIRouter, Depends

from app.api.dependencias import arbol_service, usuario_actual
from app.api.esquemas import (
    ArbolEntrada,
    ArbolSalida,
    EstadisticasSalida,
    SeguimientoEntrada,
    SeguimientoSalida,
)
from app.models.usuario import Usuario

router = APIRouter(tags=["Árboles"])


@router.post("/arboles", status_code=201)
def sembrar(
    datos: ArbolEntrada, usuario: Usuario = Depends(usuario_actual)
) -> ArbolSalida:
    arbol = arbol_service.sembrar(usuario, **datos.model_dump())
    return ArbolSalida.model_validate(arbol)


@router.get("/arboles/{arbol_id}", dependencies=[Depends(usuario_actual)])
def obtener_arbol(arbol_id: int) -> ArbolSalida:
    return ArbolSalida.model_validate(arbol_service.obtener(arbol_id))


@router.get("/arboles/{arbol_id}/seguimientos", dependencies=[Depends(usuario_actual)])
def historial(arbol_id: int) -> list[SeguimientoSalida]:
    return [
        SeguimientoSalida.model_validate(s) for s in arbol_service.historial(arbol_id)
    ]


@router.post("/arboles/{arbol_id}/seguimientos", status_code=201)
def registrar_seguimiento(
    arbol_id: int, datos: SeguimientoEntrada, usuario: Usuario = Depends(usuario_actual)
) -> SeguimientoSalida:
    seguimiento = arbol_service.registrar_seguimiento(
        usuario, arbol_id, **datos.model_dump()
    )
    return SeguimientoSalida.model_validate(seguimiento)


@router.get("/estadisticas", dependencies=[Depends(usuario_actual)])
def estadisticas() -> EstadisticasSalida:
    """Datos para la pantalla de inicio."""
    por_estado = arbol_service.resumen_por_estado()
    return EstadisticasSalida(
        total_arboles=sum(por_estado.values()),
        por_estado=por_estado,
        tasa_supervivencia=arbol_service.tasa_supervivencia(),
    )
