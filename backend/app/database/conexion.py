"""Conexión con la base de datos MySQL."""

import mysql.connector
from mysql.connector import errorcode

from app.config.settings import Configuracion
from app.exceptions import ErrorBaseDatos, ErrorDuplicado


class ConexionMySQL:
    """Ejecuta consultas en MySQL.

    Los repositorios usan esta clase y nunca se conectan por su cuenta.
    Todos los valores se envían como parámetros (%s) para evitar
    la inyección SQL.
    """

    def __init__(self, configuracion: Configuracion):
        self._config = configuracion

    def consultar(self, sql: str, parametros: tuple = ()) -> list[dict]:
        """Ejecuta un SELECT y devuelve las filas como diccionarios."""
        conexion = self._abrir()
        try:
            cursor = conexion.cursor(dictionary=True)
            cursor.execute(sql, parametros)
            return cursor.fetchall()
        except mysql.connector.Error as error:
            raise self._traducir_error(error) from error
        finally:
            conexion.close()

    def ejecutar(self, sql: str, parametros: tuple = ()) -> int:
        """Ejecuta un INSERT, UPDATE o DELETE y devuelve el id generado."""
        return self.ejecutar_transaccion([(sql, parametros)])

    def ejecutar_transaccion(self, sentencias: list[tuple[str, tuple]]) -> int:
        """Ejecuta varias sentencias como una sola transacción.

        Si alguna falla se hace ROLLBACK y no se guarda ninguna.
        Devuelve el id generado por la primera sentencia.
        """
        conexion = self._abrir()
        try:
            cursor = conexion.cursor()
            id_generado = None
            for sql, parametros in sentencias:
                cursor.execute(sql, parametros)
                if id_generado is None:
                    id_generado = cursor.lastrowid
            conexion.commit()
            return id_generado
        except mysql.connector.Error as error:
            conexion.rollback()
            raise self._traducir_error(error) from error
        finally:
            conexion.close()

    def _abrir(self):
        """Abre una conexión nueva con los datos del .env"""
        try:
            return mysql.connector.connect(
                host=self._config.db_host,
                port=self._config.db_puerto,
                user=self._config.db_usuario,
                password=self._config.db_contrasena,
                database=self._config.db_nombre,
            )
        except mysql.connector.Error as error:
            raise ErrorBaseDatos(
                "No se pudo conectar a MySQL. Revise que esté encendido y los datos del .env"
            ) from error

    @staticmethod
    def _traducir_error(error: mysql.connector.Error) -> Exception:
        """Convierte un error de MySQL en un error de la app."""
        if error.errno == errorcode.ER_DUP_ENTRY:
            return ErrorDuplicado("El registro ya existe.")
        return ErrorBaseDatos(f"Error en la base de datos: {error.msg}")
