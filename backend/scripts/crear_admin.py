"""Crea una cuenta de ADMINISTRADOR desde la terminal.

Desde la app solo se pueden registrar voluntarios (por seguridad). Use
este script para crear el primer administrador::

    python -m scripts.crear_admin

La contraseña se escribe sin mostrarse en pantalla.
"""

from __future__ import annotations

import sys
from getpass import getpass

from app.contenedor import Contenedor
from app.exceptions import SiembraError
from app.models import Rol


def main() -> int:
    """Pide los datos y registra al administrador."""
    print("=== Crear administrador ===")
    nombre = input("Nombre: ")
    correo = input("Correo: ")
    contrasena = getpass("Contraseña (mín. 8, letras y números): ")
    if contrasena != getpass("Repita la contraseña: "):
        print("ERROR: Las contraseñas no coinciden.")
        return 1

    try:
        usuario = Contenedor.desde_entorno().auth.registrar(nombre, correo, contrasena, Rol.ADMIN)
    except SiembraError as error:
        print(f"ERROR: {error}")
        return 1

    print(f"Administrador creado: {usuario.nombre} <{usuario.correo}>")
    return 0


if __name__ == "__main__":
    sys.exit(main())
