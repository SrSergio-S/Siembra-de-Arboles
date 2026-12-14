"""Crea la base de datos y sus tablas ejecutando los archivos ``.sql``.

Uso (desde la raíz del proyecto, con el entorno virtual activo)::

    python -m scripts.inicializar_bd

Ejecuta ``database/schema.sql`` y luego ``database/datos_iniciales.sql``.
Es seguro correrlo varias veces (usa ``IF NOT EXISTS`` / ``INSERT IGNORE``).
"""

from __future__ import annotations

import sys
from pathlib import Path

import mysql.connector

from app.config.settings import RAIZ_PROYECTO, ConfiguracionBD

ARCHIVOS_SQL = (
    RAIZ_PROYECTO / "database" / "schema.sql",
    RAIZ_PROYECTO / "database" / "datos_iniciales.sql",
)


class InicializadorBD:
    """Ejecuta scripts SQL contra el servidor MySQL."""

    def __init__(self, configuracion: ConfiguracionBD) -> None:
        self._cfg = configuracion

    def ejecutar(self, archivos: tuple[Path, ...]) -> None:
        """Ejecuta cada archivo en orden dentro de una sola conexión."""
        # Se conecta SIN indicar base de datos, porque puede no existir aún.
        conexion = mysql.connector.connect(
            host=self._cfg.host,
            port=self._cfg.puerto,
            user=self._cfg.usuario,
            password=self._cfg.contrasena,
            charset="utf8mb4",
        )
        try:
            cursor = conexion.cursor()
            for archivo in archivos:
                print(f"-> Ejecutando {archivo.name}")
                for sentencia in self._dividir_sentencias(archivo.read_text("utf-8")):
                    cursor.execute(sentencia)
            conexion.commit()
            cursor.close()
        finally:
            conexion.close()

    @staticmethod
    def _dividir_sentencias(sql: str) -> list[str]:
        """Separa el script por ``;`` ignorando las líneas de comentario.

        Suficiente para nuestros archivos (no usan procedimientos
        almacenados ni ``;`` dentro de textos).
        """
        sin_comentarios = "\n".join(
            linea for linea in sql.splitlines() if not linea.strip().startswith("--")
        )
        return [s.strip() for s in sin_comentarios.split(";") if s.strip()]


def main() -> int:
    """Punto de entrada del script. Devuelve el código de salida."""
    try:
        InicializadorBD(ConfiguracionBD.desde_entorno()).ejecutar(ARCHIVOS_SQL)
    except Exception as error:  # Se muestra cualquier fallo de forma clara.
        print(f"ERROR: {error}")
        return 1
    print("Base de datos lista.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
