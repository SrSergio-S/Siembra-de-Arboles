"""Crea una cuenta de administrador.

Desde la app solo se pueden crear voluntarios, por eso el primer
administrador se crea con este script (desde la carpeta backend):
    python -m scripts.crear_admin
"""

from getpass import getpass

from app.api.dependencias import auth_service
from app.exceptions import SiembraError
from app.models.enums import Rol


def main():
    print("=== Crear administrador ===")
    nombre = input("Nombre: ")
    correo = input("Correo: ")
    contrasena = getpass("Contraseña (mínimo 8, con letras y números): ")
    if contrasena != getpass("Repita la contraseña: "):
        print("Las contraseñas no coinciden.")
        return

    try:
        usuario = auth_service.registrar(nombre, correo, contrasena, Rol.ADMIN)
        print(f"Administrador creado: {usuario.nombre} ({usuario.correo})")
    except SiembraError as error:
        print(f"Error: {error}")


if __name__ == "__main__":
    main()
