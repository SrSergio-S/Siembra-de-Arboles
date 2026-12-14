"""Pruebas de catálogos (especies, zonas) y jornadas."""

from datetime import date, timedelta

import pytest

from app.exceptions import ErrorNoEncontrado, ErrorPermiso, ErrorValidacion


def test_crear_especie_limpia_espacios(catalogo):
    especie = catalogo.crear_especie("  Samán  ", descripcion="   ")
    assert especie.nombre_comun == "Samán"
    assert especie.descripcion is None


def test_especie_con_altura_negativa(catalogo):
    with pytest.raises(ErrorValidacion):
        catalogo.crear_especie("Ceiba", altura_maxima_m=-5)


@pytest.mark.parametrize(("lat", "lon"), [(95, 0), (0, 200), (6.2, None)])
def test_zona_con_coordenadas_invalidas(catalogo, lat, lon):
    with pytest.raises(ErrorValidacion):
        catalogo.crear_zona("Parque", "Medellín", lat, lon)


def test_obtener_zona_inexistente(catalogo):
    with pytest.raises(ErrorNoEncontrado):
        catalogo.obtener_zona(42)


def test_solo_admin_programa_jornadas(jornadas, catalogo, voluntario):
    zona = catalogo.crear_zona("Parque", "Medellín")
    with pytest.raises(ErrorPermiso):
        jornadas.programar("Jornada", date.today(), zona.id, voluntario)


def test_jornada_en_el_pasado(jornadas, catalogo, admin):
    zona = catalogo.crear_zona("Parque", "Medellín")
    with pytest.raises(ErrorValidacion):
        jornadas.programar("Jornada", date.today() - timedelta(days=1), zona.id, admin)


def test_listar_proximas_ordenadas(jornadas, catalogo, admin):
    zona = catalogo.crear_zona("Parque", "Medellín")
    jornadas.programar("Segunda", date.today() + timedelta(days=10), zona.id, admin)
    jornadas.programar("Primera", date.today() + timedelta(days=2), zona.id, admin)

    assert [j.nombre for j in jornadas.listar_proximas()] == ["Primera", "Segunda"]
