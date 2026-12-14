"""Pruebas del registro e inicio de sesión."""

import pytest

from app.exceptions import ErrorAutenticacion, ErrorDuplicado, ErrorValidacion


def test_registrar_guarda_hash_y_no_la_contrasena(auth):
    usuario = auth.registrar("Ana", "Ana@Ejemplo.com", "clave1234")

    assert usuario.id is not None
    assert usuario.correo == "ana@ejemplo.com"  # Se normaliza a minúsculas.
    assert "clave1234" not in usuario.contrasena_hash


def test_registrar_correo_repetido_falla(auth):
    auth.registrar("Ana", "ana@ejemplo.com", "clave1234")
    with pytest.raises(ErrorDuplicado):
        auth.registrar("Otra Ana", "ana@ejemplo.com", "clave5678")


@pytest.mark.parametrize(
    ("correo", "contrasena"),
    [
        ("no-es-correo", "clave1234"),
        ("ana@ejemplo.com", "corta1"),
        ("ana@ejemplo.com", "solotexto"),
    ],
)
def test_registrar_datos_invalidos(auth, correo, contrasena):
    with pytest.raises(ErrorValidacion):
        auth.registrar("Ana", correo, contrasena)


def test_iniciar_sesion_correcto(auth):
    auth.registrar("Ana", "ana@ejemplo.com", "clave1234")
    assert auth.iniciar_sesion(" ANA@ejemplo.com ", "clave1234").nombre == "Ana"


@pytest.mark.parametrize(
    ("correo", "contrasena"),
    [("ana@ejemplo.com", "incorrecta1"), ("nadie@ejemplo.com", "clave1234")],
)
def test_iniciar_sesion_incorrecto(auth, correo, contrasena):
    auth.registrar("Ana", "ana@ejemplo.com", "clave1234")
    with pytest.raises(ErrorAutenticacion):
        auth.iniciar_sesion(correo, contrasena)
