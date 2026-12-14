"""Conexión a MySQL usando un *pool* de conexiones.

Un *pool* mantiene varias conexiones abiertas y las reutiliza, lo que es
mucho más rápido que abrir una conexión nueva en cada consulta.
"""

from __future__ import annotations

import logging
from collections.abc import Iterator
from contextlib import contextmanager

import mysql.connector
from mysql.connector import errorcode
from mysql.connector.cursor import MySQLCursorDict
from mysql.connector.pooling import MySQLConnectionPool

from app.config.settings import ConfiguracionBD
from app.exceptions import ErrorBaseDatos, ErrorDuplicado

logger = logging.getLogger(__name__)


class ConexionMySQL:
    """Administra las conexiones a MySQL de toda la aplicación.

    Se crea UNA sola instancia (en ``app.contenedor``) y se comparte con
    todos los repositorios mediante inyección de dependencias.

    Ejemplo::

        conexion = ConexionMySQL(ConfiguracionBD.desde_entorno())
        with conexion.cursor() as cursor:
            cursor.execute("SELECT * FROM especies")
            filas = cursor.fetchall()
    """

    NOMBRE_POOL = "pool_siembra"

    def __init__(self, configuracion: ConfiguracionBD) -> None:
        """Guarda la configuración. El pool se crea en el primer uso."""
        self._configuracion = configuracion
        self._pool: MySQLConnectionPool | None = None

    # ------------------------------------------------------------------
    # API pública
    # ------------------------------------------------------------------
    @contextmanager
    def cursor(self, confirmar: bool = False) -> Iterator[MySQLCursorDict]:
        """Entrega un cursor que devuelve cada fila como diccionario.

        Args:
            confirmar: Si es ``True`` hace ``COMMIT`` al terminar el bloque
                ``with`` sin errores (usar en INSERT/UPDATE/DELETE). Si
                ocurre un error, siempre se hace ``ROLLBACK``.

        Raises:
            ErrorDuplicado: Si se viola una restricción ``UNIQUE``.
            ErrorBaseDatos: Ante cualquier otro error de MySQL.
        """
        try:
            conexion = self._obtener_pool().get_connection()
        except mysql.connector.Error as error:
            # Por ejemplo: el pool se quedó sin conexiones libres.
            raise self._traducir_error(error) from error
        cursor = conexion.cursor(dictionary=True)
        try:
            yield cursor
            if confirmar:
                conexion.commit()
        except mysql.connector.Error as error:
            conexion.rollback()
            raise self._traducir_error(error) from error
        except Exception:
            conexion.rollback()
            raise
        finally:
            cursor.close()
            conexion.close()  # En un pool, close() devuelve la conexión.

    def probar_conexion(self) -> bool:
        """Ejecuta ``SELECT 1`` para comprobar que MySQL responde."""
        with self.cursor() as cursor:
            cursor.execute("SELECT 1 AS ok")
            return cursor.fetchone()["ok"] == 1

    # ------------------------------------------------------------------
    # Métodos privados
    # ------------------------------------------------------------------
    def _obtener_pool(self) -> MySQLConnectionPool:
        """Crea el pool la primera vez que se necesita (inicialización perezosa)."""
        if self._pool is None:
            cfg = self._configuracion
            try:
                self._pool = MySQLConnectionPool(
                    pool_name=self.NOMBRE_POOL,
                    pool_size=cfg.tamano_pool,
                    host=cfg.host,
                    port=cfg.puerto,
                    user=cfg.usuario,
                    password=cfg.contrasena,
                    database=cfg.base_datos,
                    charset="utf8mb4",
                    collation="utf8mb4_unicode_ci",
                    autocommit=False,
                )
                logger.info("Pool de conexiones creado (%s:%s)", cfg.host, cfg.puerto)
            except mysql.connector.Error as error:
                raise ErrorBaseDatos(
                    f"No se pudo conectar a MySQL en {cfg.host}:{cfg.puerto}. "
                    "Verifique que el servidor esté encendido y los datos del .env."
                ) from error
        return self._pool

    @staticmethod
    def _traducir_error(error: mysql.connector.Error) -> Exception:
        """Convierte un error de MySQL en una excepción propia de la app."""
        logger.error("Error de MySQL: %s", error)
        if error.errno == errorcode.ER_DUP_ENTRY:
            return ErrorDuplicado("El registro ya existe.")
        return ErrorBaseDatos("Ocurrió un error al acceder a la base de datos.")
