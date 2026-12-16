"""Configuración de la aplicación, leída desde el archivo .env."""

import os
from pathlib import Path

from dotenv import load_dotenv

from app.exceptions import ErrorConfiguracion

# Carpeta backend/ (donde está el archivo .env)
CARPETA_BACKEND = Path(__file__).resolve().parents[2]


class Configuracion:
    """Guarda los datos de conexión y la clave secreta de la API.

    Las contraseñas no se escriben en el código: se leen del archivo .env,
    que no se sube a GitHub.
    """

    def __init__(self):
        load_dotenv(CARPETA_BACKEND / ".env")

        self.db_host = os.getenv("DB_HOST", "localhost")
        self.db_puerto = int(os.getenv("DB_PORT", "3306"))
        self.db_usuario = os.getenv("DB_USER", "")
        self.db_contrasena = os.getenv("DB_PASSWORD", "")
        self.db_nombre = os.getenv("DB_NAME", "siembra_arboles")
        self.clave_secreta = os.getenv("API_SECRET_KEY", "")

        if not self.db_usuario:
            raise ErrorConfiguracion("Falta DB_USER en el archivo .env")
        if len(self.clave_secreta) < 32:
            raise ErrorConfiguracion("API_SECRET_KEY debe tener al menos 32 caracteres")
