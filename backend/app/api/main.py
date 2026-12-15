"""Aplicación FastAPI: punto de entrada de la API REST.

La app de Expo se comunica SOLO con esta API (nunca directo con MySQL).
Documentación interactiva, con la API encendida: http://localhost:8000/docs
"""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import __version__
from app.api.errores import registrar_manejadores
from app.api.rutas import arboles, auth, catalogo, jornadas
from app.api.tokens import GestorTokens
from app.config.settings import ConfiguracionAPI
from app.contenedor import Contenedor


def crear_app(
    contenedor: Contenedor | None = None,
    configuracion: ConfiguracionAPI | None = None,
) -> FastAPI:
    """Fábrica de la aplicación (*application factory*).

    Args:
        contenedor: Servicios a usar. Por defecto se conectan a MySQL
            según el ``.env``; en las pruebas se pasan servicios falsos.
        configuracion: Configuración de la API. Por defecto, la del ``.env``.
    """
    configuracion = configuracion or ConfiguracionAPI.desde_entorno()

    app = FastAPI(
        title="API Siembra de Árboles",
        version=__version__,
        description="Servicios para la app móvil de registro y seguimiento de árboles.",
    )

    # Se guardan en el estado de la app para que las dependencias los usen.
    app.state.contenedor = contenedor or Contenedor.desde_entorno()
    app.state.tokens = GestorTokens(configuracion.clave_secreta, configuracion.minutos_token)

    # CORS: necesario para probar la app de Expo en el navegador (modo web).
    # La autenticación es por token, no por cookies, así que es seguro.
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )

    registrar_manejadores(app)
    for modulo in (auth, catalogo, arboles, jornadas):
        app.include_router(modulo.router)

    @app.get("/salud", tags=["Sistema"])
    def salud() -> dict[str, str]:
        """Permite a la app comprobar que la API está encendida."""
        return {"estado": "ok", "version": __version__}

    return app
