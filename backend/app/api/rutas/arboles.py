"""Rutas de siembra, seguimiento y estadísticas de árboles."""

from __future__ import annotations

from fastapi import APIRouter, status

from app.api.dependencias import Servicios, UsuarioActual
from app.api.esquemas import (
    ArbolEntrada,
    ArbolSalida,
    EstadisticasSalida,
    SeguimientoEntrada,
    SeguimientoSalida,
)

router = APIRouter(tags=["Árboles"])


@router.post("/arboles", status_code=status.HTTP_201_CREATED)
def sembrar(datos: ArbolEntrada, servicios: Servicios, usuario: UsuarioActual) -> ArbolSalida:
    """Registra un árbol sembrado por el usuario actual."""
    arbol = servicios.arboles.sembrar(usuario, **datos.model_dump())
    return ArbolSalida.model_validate(arbol)


@router.get("/arboles/{arbol_id}")
def obtener_arbol(arbol_id: int, servicios: Servicios, _: UsuarioActual) -> ArbolSalida:
    """Detalle de un árbol."""
    return ArbolSalida.model_validate(servicios.arboles.obtener(arbol_id))


@router.get("/arboles/{arbol_id}/seguimientos")
def historial(arbol_id: int, servicios: Servicios, _: UsuarioActual) -> list[SeguimientoSalida]:
    """Historial de seguimientos de un árbol (el más reciente primero)."""
    return [SeguimientoSalida.model_validate(s) for s in servicios.arboles.historial(arbol_id)]


@router.post("/arboles/{arbol_id}/seguimientos", status_code=status.HTTP_201_CREATED)
def registrar_seguimiento(
    arbol_id: int, datos: SeguimientoEntrada, servicios: Servicios, usuario: UsuarioActual
) -> SeguimientoSalida:
    """Registra una visita de control y actualiza el estado del árbol."""
    seguimiento = servicios.arboles.registrar_seguimiento(usuario, arbol_id, **datos.model_dump())
    return SeguimientoSalida.model_validate(seguimiento)


@router.get("/estadisticas")
def estadisticas(servicios: Servicios, _: UsuarioActual) -> EstadisticasSalida:
    """Totales por estado y tasa de supervivencia (para la pantalla de inicio)."""
    por_estado = servicios.arboles.resumen_por_estado()
    return EstadisticasSalida(
        total_arboles=sum(por_estado.values()),
        por_estado=por_estado,
        tasa_supervivencia=servicios.arboles.tasa_supervivencia(),
    )
