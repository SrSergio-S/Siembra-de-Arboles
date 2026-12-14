"""Lectura de la configuración desde variables de entorno / archivo ``.env``.

Las credenciales de la base de datos NUNCA se escriben en el código:
se leen del archivo ``.env`` (que está en ``.gitignore``). Use
``.env.example`` como plantilla.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

from app.exceptions import ErrorConfiguracion

# Raíz del proyecto (carpeta que contiene ``app/``).
RAIZ_PROYECTO = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class ConfiguracionBD:
    """Parámetros de conexión a MySQL.

    Es inmutable (``frozen=True``) para que nadie modifique la
    configuración por accidente mientras la app está corriendo.
    """

    host: str
    puerto: int
    usuario: str
    contrasena: str
    base_datos: str
    tamano_pool: int = 5

    @classmethod
    def desde_entorno(cls, archivo_env: Path | None = None) -> ConfiguracionBD:
        """Construye la configuración leyendo el archivo ``.env``.

        Args:
            archivo_env: Ruta opcional a un ``.env``. Por defecto usa el
                de la raíz del proyecto.

        Raises:
            ErrorConfiguracion: Si falta una variable obligatoria o el
                puerto / tamaño del pool no son números válidos.
        """
        load_dotenv(archivo_env or RAIZ_PROYECTO / ".env")

        return cls(
            host=os.getenv("DB_HOST", "localhost"),
            puerto=cls._leer_entero("DB_PORT", 3306),
            usuario=cls._leer_obligatoria("DB_USER"),
            contrasena=os.getenv("DB_PASSWORD", ""),
            base_datos=os.getenv("DB_NAME", "siembra_arboles"),
            tamano_pool=cls._leer_entero("DB_POOL_SIZE", 5),
        )

    @staticmethod
    def _leer_obligatoria(nombre: str) -> str:
        """Devuelve la variable ``nombre`` o lanza un error si no existe."""
        valor = os.getenv(nombre)
        if not valor:
            raise ErrorConfiguracion(
                f"Falta la variable '{nombre}' en el archivo .env "
                "(use .env.example como plantilla)."
            )
        return valor

    @staticmethod
    def _leer_entero(nombre: str, por_defecto: int) -> int:
        """Lee una variable numérica, usando ``por_defecto`` si no existe."""
        valor = os.getenv(nombre)
        if valor is None or valor == "":
            return por_defecto
        try:
            return int(valor)
        except ValueError as error:
            raise ErrorConfiguracion(
                f"La variable '{nombre}' debe ser un número entero."
            ) from error
