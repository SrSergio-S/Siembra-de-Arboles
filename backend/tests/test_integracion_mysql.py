"""Prueba de punta a punta contra un servidor MySQL REAL.

Se omite automáticamente si no hay conexión. Para ejecutarla:

1. Tener MySQL encendido y el archivo ``.env`` configurado.
2. Ejecutar ``python -m scripts.inicializar_bd``.
3. Ejecutar ``pytest -m integracion``.

ATENCIÓN: crea datos de prueba en la base de datos configurada y los
borra al terminar. Úsela con una base de datos de desarrollo.
"""

from __future__ import annotations

import uuid

import pytest

from app.contenedor import Contenedor
from app.exceptions import ErrorDuplicado, SiembraError
from app.models import EstadoArbol, Rol

pytestmark = pytest.mark.integracion


@pytest.fixture(scope="module")
def contenedor() -> Contenedor:
    try:
        contenedor = Contenedor.desde_entorno()
        contenedor.conexion.probar_conexion()
    except SiembraError as error:
        pytest.skip(f"MySQL no disponible: {error}")
    return contenedor


def test_flujo_completo(contenedor):
    sufijo = uuid.uuid4().hex[:8]  # Evita choques con datos existentes.
    conexion = contenedor.conexion

    usuario = contenedor.auth.registrar(
        "Prueba", f"prueba_{sufijo}@ejemplo.com", "clave1234", Rol.ADMIN
    )
    try:
        assert contenedor.auth.iniciar_sesion(usuario.correo, "clave1234").id == usuario.id
        with pytest.raises(ErrorDuplicado):
            contenedor.catalogo.crear_especie("Ceiba")  # Ya existe por datos_iniciales.sql

        especie = contenedor.catalogo.crear_especie(f"Especie {sufijo}", altura_maxima_m=12.5)
        zona = contenedor.catalogo.crear_zona(f"Zona {sufijo}", "Medellín", 6.251234, -75.563456)
        assert contenedor.catalogo.obtener_zona(zona.id).latitud == pytest.approx(6.251234)

        arbol = contenedor.arboles.sembrar(usuario, especie.id, zona.id, notas="Prueba")
        contenedor.arboles.registrar_seguimiento(usuario, arbol.id, EstadoArbol.CRECIENDO, 35.5)

        assert contenedor.arboles.obtener(arbol.id).estado is EstadoArbol.CRECIENDO
        assert contenedor.arboles.historial(arbol.id)[0].altura_cm == 35.5
        assert contenedor.arboles.resumen_por_estado()[EstadoArbol.CRECIENDO] >= 1
    finally:
        # Limpieza: los seguimientos se borran en cascada con el árbol.
        with conexion.cursor(confirmar=True) as cursor:
            cursor.execute("DELETE FROM arboles WHERE sembrado_por = %s", (usuario.id,))
            cursor.execute("DELETE FROM zonas WHERE nombre = %s", (f"Zona {sufijo}",))
            cursor.execute("DELETE FROM especies WHERE nombre_comun = %s", (f"Especie {sufijo}",))
            cursor.execute("DELETE FROM usuarios WHERE id = %s", (usuario.id,))
