"""Rutas de los catálogos: especies y zonas."""

from __future__ import annotations

from fastapi import APIRouter, status

from app.api.dependencias import AdminActual, Servicios, UsuarioActual
from app.api.esquemas import (
    ArbolSalida,
    EspecieEntrada,
    EspecieSalida,
    ZonaEntrada,
    ZonaSalida,
)

router = APIRouter(tags=["Catálogos"])


# ----------------------------------------------------------------------
# Especies
# ----------------------------------------------------------------------
@router.get("/especies")
def listar_especies(
    servicios: Servicios, _: UsuarioActual, buscar: str = ""
) -> list[EspecieSalida]:
    """Lista las especies; ``?buscar=texto`` filtra por nombre."""
    especies = servicios.catalogo.buscar_especies(buscar)
    return [EspecieSalida.model_validate(e) for e in especies]


@router.post("/especies", status_code=status.HTTP_201_CREATED)
def crear_especie(datos: EspecieEntrada, servicios: Servicios, _: AdminActual) -> EspecieSalida:
    """Agrega una especie al catálogo (solo administradores)."""
    especie = servicios.catalogo.crear_especie(**datos.model_dump())
    return EspecieSalida.model_validate(especie)


# ----------------------------------------------------------------------
# Zonas
# ----------------------------------------------------------------------
@router.get("/zonas")
def listar_zonas(servicios: Servicios, _: UsuarioActual) -> list[ZonaSalida]:
    """Lista todas las zonas de siembra."""
    return [ZonaSalida.model_validate(z) for z in servicios.catalogo.listar_zonas()]


@router.post("/zonas", status_code=status.HTTP_201_CREATED)
def crear_zona(datos: ZonaEntrada, servicios: Servicios, _: AdminActual) -> ZonaSalida:
    """Registra una zona de siembra (solo administradores)."""
    zona = servicios.catalogo.crear_zona(**datos.model_dump())
    return ZonaSalida.model_validate(zona)


@router.get("/zonas/{zona_id}")
def obtener_zona(zona_id: int, servicios: Servicios, _: UsuarioActual) -> ZonaSalida:
    """Detalle de una zona."""
    return ZonaSalida.model_validate(servicios.catalogo.obtener_zona(zona_id))


@router.get("/zonas/{zona_id}/arboles")
def arboles_de_zona(zona_id: int, servicios: Servicios, _: UsuarioActual) -> list[ArbolSalida]:
    """Árboles sembrados en una zona."""
    servicios.catalogo.obtener_zona(zona_id)  # 404 si la zona no existe.
    return [ArbolSalida.model_validate(a) for a in servicios.arboles.listar_por_zona(zona_id)]
