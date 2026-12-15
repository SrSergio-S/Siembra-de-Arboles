"""Enciende la API.

Uso (desde la carpeta ``backend``, con el entorno virtual activo)::

    python -m app.api

Escucha en ``0.0.0.0:8000`` para que el celular con Expo Go, conectado a
la MISMA red Wi-Fi, pueda llegar al computador.
"""

from __future__ import annotations

import logging

import uvicorn

from app.config.settings import ConfiguracionAPI


def main() -> None:
    """Lee la configuración e inicia el servidor Uvicorn."""
    logging.basicConfig(level=logging.INFO)
    configuracion = ConfiguracionAPI.desde_entorno()
    uvicorn.run(
        "app.api.main:crear_app",
        factory=True,
        host=configuracion.host,
        port=configuracion.puerto,
        reload=True,  # Reinicia solo al guardar cambios (modo desarrollo).
    )


if __name__ == "__main__":
    main()
