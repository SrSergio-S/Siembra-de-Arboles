from fastapi import APIRouter, Depends

from app.api.dependencias import (
    admin_actual,
    arbol_service,
    catalogo_service,
    usuario_actual,
)
from app.api.esquemas import (
    ArbolSalida,
    EspecieEntrada,
    EspecieSalida,
    ZonaEntrada,
    ZonaSalida,
)

router = APIRouter(tags=["Especies y zonas"])


@router.get("/especies", dependencies=[Depends(usuario_actual)])
def listar_especies() -> list[EspecieSalida]:
    return [EspecieSalida.model_validate(e) for e in catalogo_service.listar_especies()]


@router.post("/especies", status_code=201, dependencies=[Depends(admin_actual)])
def crear_especie(datos: EspecieEntrada) -> EspecieSalida:
    """Solo administradores."""
    especie = catalogo_service.crear_especie(**datos.model_dump())
    return EspecieSalida.model_validate(especie)


@router.get("/zonas", dependencies=[Depends(usuario_actual)])
def listar_zonas() -> list[ZonaSalida]:
    return [ZonaSalida.model_validate(z) for z in catalogo_service.listar_zonas()]


@router.post("/zonas", status_code=201, dependencies=[Depends(admin_actual)])
def crear_zona(datos: ZonaEntrada) -> ZonaSalida:
    """Solo administradores."""
    zona = catalogo_service.crear_zona(**datos.model_dump())
    return ZonaSalida.model_validate(zona)


@router.get("/zonas/{zona_id}", dependencies=[Depends(usuario_actual)])
def obtener_zona(zona_id: int) -> ZonaSalida:
    return ZonaSalida.model_validate(catalogo_service.obtener_zona(zona_id))


@router.get("/zonas/{zona_id}/arboles", dependencies=[Depends(usuario_actual)])
def arboles_de_zona(zona_id: int) -> list[ArbolSalida]:
    catalogo_service.obtener_zona(zona_id)  # Error 404 si la zona no existe.
    return [
        ArbolSalida.model_validate(a) for a in arbol_service.listar_por_zona(zona_id)
    ]
