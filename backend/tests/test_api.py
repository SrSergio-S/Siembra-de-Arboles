"""Pruebas de la API REST usando servicios con repositorios falsos."""

from __future__ import annotations

from dataclasses import dataclass

import pytest
from fastapi.testclient import TestClient

from app.api.main import crear_app
from app.config.settings import ConfiguracionAPI
from app.models import Rol
from app.services import ArbolService, AuthService, CatalogoService, JornadaService

CONTRASENA = "clave1234"


@dataclass
class ServiciosFalsos:
    """Mismos atributos que ``Contenedor``, pero sin MySQL."""

    auth: AuthService
    catalogo: CatalogoService
    jornadas: JornadaService
    arboles: ArbolService


@pytest.fixture
def servicios(auth, catalogo, jornadas, arboles) -> ServiciosFalsos:
    return ServiciosFalsos(auth, catalogo, jornadas, arboles)


@pytest.fixture
def cliente(servicios) -> TestClient:
    configuracion = ConfiguracionAPI(clave_secreta="x" * 32)
    return TestClient(crear_app(servicios, configuracion))


def _cabecera(cliente: TestClient, correo: str) -> dict[str, str]:
    """Inicia sesión y devuelve la cabecera Authorization."""
    respuesta = cliente.post("/auth/login", json={"correo": correo, "contrasena": CONTRASENA})
    return {"Authorization": f"Bearer {respuesta.json()['token']}"}


@pytest.fixture
def admin_h(cliente, servicios) -> dict[str, str]:
    servicios.auth.registrar("Ana", "ana@ejemplo.com", CONTRASENA, Rol.ADMIN)
    return _cabecera(cliente, "ana@ejemplo.com")


@pytest.fixture
def voluntario_h(cliente) -> dict[str, str]:
    datos = {"nombre": "Luis", "correo": "luis@ejemplo.com", "contrasena": CONTRASENA}
    respuesta = cliente.post("/auth/registro", json=datos)
    assert respuesta.status_code == 201
    return {"Authorization": f"Bearer {respuesta.json()['token']}"}


def test_salud(cliente):
    assert cliente.get("/salud").json()["estado"] == "ok"


def test_registro_no_devuelve_hash(cliente):
    datos = {"nombre": "Luis", "correo": "luis@ejemplo.com", "contrasena": CONTRASENA}
    usuario = cliente.post("/auth/registro", json=datos).json()["usuario"]
    assert usuario["rol"] == "voluntario"
    assert "contrasena_hash" not in usuario


def test_login_incorrecto_da_401(cliente, voluntario_h):
    respuesta = cliente.post(
        "/auth/login", json={"correo": "luis@ejemplo.com", "contrasena": "otra12345"}
    )
    assert respuesta.status_code == 401
    assert respuesta.json() == {"detalle": "Correo o contraseña incorrectos."}


@pytest.mark.parametrize("cabecera", [{}, {"Authorization": "Bearer token-falso"}])
def test_rutas_protegidas_sin_sesion(cliente, cabecera):
    assert cliente.get("/zonas", headers=cabecera).status_code == 401


def test_voluntario_no_crea_zonas(cliente, voluntario_h):
    respuesta = cliente.post(
        "/zonas", json={"nombre": "Parque", "municipio": "Cali"}, headers=voluntario_h
    )
    assert respuesta.status_code == 403


def test_json_invalido_da_422_en_espanol(cliente, admin_h):
    respuesta = cliente.post("/zonas", json={"nombre": "Parque"}, headers=admin_h)
    assert respuesta.status_code == 422
    assert "municipio" in respuesta.json()["detalle"]


def test_flujo_siembra_y_seguimiento(cliente, admin_h, voluntario_h):
    especie = cliente.post("/especies", json={"nombre_comun": "Ceiba"}, headers=admin_h).json()
    zona = cliente.post(
        "/zonas",
        json={"nombre": "Parque", "municipio": "Cali", "latitud": 3.45, "longitud": -76.53},
        headers=admin_h,
    ).json()

    respuesta = cliente.post(
        "/arboles",
        json={"especie_id": especie["id"], "zona_id": zona["id"], "notas": "Primero"},
        headers=voluntario_h,
    )
    assert respuesta.status_code == 201
    arbol_id = respuesta.json()["id"]

    respuesta = cliente.post(
        f"/arboles/{arbol_id}/seguimientos",
        json={"estado": "creciendo", "altura_cm": 50},
        headers=voluntario_h,
    )
    assert respuesta.status_code == 201

    assert cliente.get(f"/arboles/{arbol_id}", headers=voluntario_h).json()["estado"] == "creciendo"
    assert len(cliente.get(f"/zonas/{zona['id']}/arboles", headers=voluntario_h).json()) == 1

    estadisticas = cliente.get("/estadisticas", headers=voluntario_h).json()
    assert estadisticas["total_arboles"] == 1
    assert estadisticas["por_estado"]["creciendo"] == 1
    assert estadisticas["tasa_supervivencia"] == 100.0


def test_arbol_inexistente_da_404(cliente, voluntario_h):
    assert cliente.get("/arboles/999", headers=voluntario_h).status_code == 404
