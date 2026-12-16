"""Crea la base de datos y las tablas.

Uso (desde la carpeta backend):
    python -m scripts.inicializar_bd

Ejecuta database/schema.sql y luego database/datos_iniciales.sql.
También se puede hacer a mano copiando esos archivos en phpMyAdmin.
"""

import mysql.connector

from app.config.settings import CARPETA_BACKEND, Configuracion

ARCHIVOS_SQL = ["schema.sql", "datos_iniciales.sql"]


def leer_sentencias(ruta) -> list[str]:
    """Separa el archivo .sql por ';' quitando los comentarios (--)."""
    lineas = [
        linea
        for linea in ruta.read_text("utf-8").splitlines()
        if not linea.strip().startswith("--")
    ]
    return [s.strip() for s in "\n".join(lineas).split(";") if s.strip()]


def main():
    config = Configuracion()
    # Se conecta sin indicar la base de datos porque todavía puede no existir.
    conexion = mysql.connector.connect(
        host=config.db_host,
        port=config.db_puerto,
        user=config.db_usuario,
        password=config.db_contrasena,
    )
    cursor = conexion.cursor()
    for nombre in ARCHIVOS_SQL:
        print(f"Ejecutando {nombre}...")
        for sentencia in leer_sentencias(CARPETA_BACKEND / "database" / nombre):
            cursor.execute(sentencia)
    conexion.commit()
    conexion.close()
    print("Base de datos lista.")


if __name__ == "__main__":
    main()
