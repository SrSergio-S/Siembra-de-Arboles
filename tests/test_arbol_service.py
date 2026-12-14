"""Pruebas de siembra, seguimiento y estadísticas."""

from datetime import date, timedelta

import pytest

from app.exceptions import ErrorNoEncontrado, ErrorValidacion
from app.models import EstadoArbol


@pytest.fixture
def especie_y_zona(catalogo):
    especie = catalogo.crear_especie("Ceiba", "Ceiba pentandra")
    zona = catalogo.crear_zona("Parque Central", "Medellín", 6.25, -75.56)
    return especie, zona


def test_sembrar_arbol(arboles, voluntario, especie_y_zona):
    especie, zona = especie_y_zona
    arbol = arboles.sembrar(voluntario, especie.id, zona.id)

    assert arbol.id is not None
    assert arbol.estado is EstadoArbol.SEMBRADO
    assert arbol.fecha_siembra == date.today()


def test_sembrar_con_especie_inexistente(arboles, voluntario, especie_y_zona):
    _, zona = especie_y_zona
    with pytest.raises(ErrorNoEncontrado):
        arboles.sembrar(voluntario, especie_id=999, zona_id=zona.id)


def test_sembrar_en_fecha_futura(arboles, voluntario, especie_y_zona):
    especie, zona = especie_y_zona
    with pytest.raises(ErrorValidacion):
        arboles.sembrar(voluntario, especie.id, zona.id, date.today() + timedelta(days=1))


def test_sembrar_con_jornada_de_otra_zona(
    arboles, jornadas, catalogo, admin, voluntario, especie_y_zona
):
    especie, zona = especie_y_zona
    otra_zona = catalogo.crear_zona("Vereda El Roble", "Envigado")
    jornada = jornadas.programar("Jornada", date.today(), otra_zona.id, admin)

    with pytest.raises(ErrorValidacion):
        arboles.sembrar(voluntario, especie.id, zona.id, jornada_id=jornada.id)


def test_seguimiento_actualiza_estado(arboles, voluntario, especie_y_zona):
    especie, zona = especie_y_zona
    arbol = arboles.sembrar(voluntario, especie.id, zona.id)

    arboles.registrar_seguimiento(voluntario, arbol.id, EstadoArbol.CRECIENDO, altura_cm=40)

    assert arboles.obtener(arbol.id).estado is EstadoArbol.CRECIENDO
    assert len(arboles.historial(arbol.id)) == 1


def test_no_se_hace_seguimiento_a_arbol_muerto(arboles, voluntario, especie_y_zona):
    especie, zona = especie_y_zona
    arbol = arboles.sembrar(voluntario, especie.id, zona.id)
    arboles.registrar_seguimiento(voluntario, arbol.id, EstadoArbol.MUERTO)

    with pytest.raises(ErrorValidacion):
        arboles.registrar_seguimiento(voluntario, arbol.id, EstadoArbol.CRECIENDO)


def test_tasa_supervivencia(arboles, voluntario, especie_y_zona):
    especie, zona = especie_y_zona
    assert arboles.tasa_supervivencia() == 0.0  # Sin árboles.

    ids = [arboles.sembrar(voluntario, especie.id, zona.id).id for _ in range(4)]
    arboles.registrar_seguimiento(voluntario, ids[0], EstadoArbol.MUERTO)

    assert arboles.tasa_supervivencia() == 75.0
