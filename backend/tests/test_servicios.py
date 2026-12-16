"""Pruebas de las reglas del negocio (se ejecutan con: pytest).

En lugar de MySQL se usan repositorios "falsos" que guardan los datos en
una lista. Así se prueban los servicios sin necesitar la base de datos.
"""

from datetime import date, timedelta

import pytest

from app.exceptions import ErrorAutenticacion, ErrorDuplicado, ErrorValidacion
from app.models.enums import EstadoArbol
from app.models.especie import Especie
from app.models.usuario import Usuario
from app.models.zona import Zona
from app.services.arbol_service import ArbolService
from app.services.auth_service import AuthService
from app.utils.seguridad import GestorContrasenas


class RepositorioFalso:
    """Imita un repositorio guardando los objetos en memoria."""

    def __init__(self):
        self.datos = []

    def insertar(self, objeto):
        objeto.id = len(self.datos) + 1
        self.datos.append(objeto)
        return objeto

    def obtener_por_id(self, id_buscado):
        return next((o for o in self.datos if o.id == id_buscado), None)

    def buscar_por_correo(self, correo):
        return next((o for o in self.datos if o.correo == correo), None)

    def contar_por_estado(self):
        conteo = {estado: 0 for estado in EstadoArbol}
        for arbol in self.datos:
            conteo[arbol.estado] += 1
        return conteo


class SeguimientosFalsos(RepositorioFalso):
    """Al guardar un seguimiento también cambia el estado del árbol."""

    def __init__(self, arboles):
        super().__init__()
        self.arboles = arboles

    def insertar(self, seguimiento):
        self.arboles.obtener_por_id(seguimiento.arbol_id).estado = seguimiento.estado
        return super().insertar(seguimiento)


# ---------------------- Usuarios ----------------------


@pytest.fixture
def auth():
    return AuthService(RepositorioFalso(), GestorContrasenas(iteraciones=1000))


def test_registrar_guarda_la_contrasena_cifrada(auth):
    usuario = auth.registrar("Ana", "Ana@Correo.com", "clave1234")
    assert usuario.correo == "ana@correo.com"
    assert "clave1234" not in usuario.contrasena_hash


def test_no_se_repite_el_correo(auth):
    auth.registrar("Ana", "ana@correo.com", "clave1234")
    with pytest.raises(ErrorDuplicado):
        auth.registrar("Otra", "ana@correo.com", "clave5678")


def test_contrasena_debil(auth):
    with pytest.raises(ErrorValidacion):
        auth.registrar("Ana", "ana@correo.com", "123")


def test_login(auth):
    auth.registrar("Ana", "ana@correo.com", "clave1234")
    assert auth.iniciar_sesion("ana@correo.com", "clave1234").nombre == "Ana"
    with pytest.raises(ErrorAutenticacion):
        auth.iniciar_sesion("ana@correo.com", "incorrecta1")


# ---------------------- Árboles ----------------------


@pytest.fixture
def servicio_arboles():
    especies, zonas, arboles = (
        RepositorioFalso(),
        RepositorioFalso(),
        RepositorioFalso(),
    )
    especies.insertar(Especie(nombre_comun="Ceiba"))
    zonas.insertar(Zona(nombre="Parque", municipio="Medellín"))
    return ArbolService(
        arboles, SeguimientosFalsos(arboles), especies, zonas, RepositorioFalso()
    )


@pytest.fixture
def voluntario():
    return Usuario(id=1, nombre="Luis", correo="luis@correo.com", contrasena_hash="x")


def test_sembrar_y_hacer_seguimiento(servicio_arboles, voluntario):
    arbol = servicio_arboles.sembrar(voluntario, especie_id=1, zona_id=1)
    assert arbol.estado == EstadoArbol.SEMBRADO

    servicio_arboles.registrar_seguimiento(
        voluntario, arbol.id, EstadoArbol.CRECIENDO, 40
    )
    assert servicio_arboles.obtener(arbol.id).estado == EstadoArbol.CRECIENDO


def test_no_se_siembra_en_fecha_futura(servicio_arboles, voluntario):
    manana = date.today() + timedelta(days=1)
    with pytest.raises(ErrorValidacion):
        servicio_arboles.sembrar(
            voluntario, especie_id=1, zona_id=1, fecha_siembra=manana
        )


def test_arbol_muerto_no_tiene_seguimiento(servicio_arboles, voluntario):
    arbol = servicio_arboles.sembrar(voluntario, especie_id=1, zona_id=1)
    servicio_arboles.registrar_seguimiento(voluntario, arbol.id, EstadoArbol.MUERTO)
    with pytest.raises(ErrorValidacion):
        servicio_arboles.registrar_seguimiento(
            voluntario, arbol.id, EstadoArbol.CRECIENDO
        )


def test_tasa_supervivencia(servicio_arboles, voluntario):
    for _ in range(4):
        servicio_arboles.sembrar(voluntario, especie_id=1, zona_id=1)
    servicio_arboles.registrar_seguimiento(voluntario, 1, EstadoArbol.MUERTO)
    assert servicio_arboles.tasa_supervivencia() == 75.0
