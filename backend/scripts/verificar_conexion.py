"""Comprueba que la aplicación puede conectarse a MySQL.

Uso (desde la raíz del proyecto)::

    python -m scripts.verificar_conexion
"""

from __future__ import annotations

import sys

from app.contenedor import Contenedor
from app.exceptions import SiembraError


def main() -> int:
    """Intenta conectarse y lista las especies del catálogo."""
    try:
        contenedor = Contenedor.desde_entorno()
        contenedor.conexion.probar_conexion()
        especies = contenedor.catalogo.listar_especies()
    except SiembraError as error:
        print(f"ERROR: {error}")
        return 1

    print("Conexión exitosa a MySQL.")
    print(f"Especies registradas: {len(especies)}")
    for especie in especies:
        print(f"  - {especie.nombre_comun} ({especie.nombre_cientifico})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
