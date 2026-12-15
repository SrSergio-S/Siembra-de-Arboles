from datetime import date

from app.models.jornada import Jornada
from app.repositories.repositorio_base import RepositorioBase


class JornadaRepository(RepositorioBase):
    """Consultas de la tabla jornadas."""

    def insertar(self, jornada: Jornada) -> Jornada:
        jornada.id = self._conexion.ejecutar(
            "INSERT INTO jornadas (nombre, fecha, zona_id, responsable_id, descripcion) "
            "VALUES (%s, %s, %s, %s, %s)",
            (
                jornada.nombre,
                jornada.fecha,
                jornada.zona_id,
                jornada.responsable_id,
                jornada.descripcion,
            ),
        )
        return jornada

    def obtener_por_id(self, jornada_id: int) -> Jornada | None:
        return self._buscar_uno("SELECT * FROM jornadas WHERE id = %s", (jornada_id,))

    def listar_desde(self, fecha: date) -> list[Jornada]:
        """Jornadas desde la fecha indicada, la más cercana primero."""
        return self._buscar_varios(
            "SELECT * FROM jornadas WHERE fecha >= %s ORDER BY fecha", (fecha,)
        )

    def _a_modelo(self, fila: dict) -> Jornada:
        return Jornada(
            id=fila["id"],
            nombre=fila["nombre"],
            fecha=fila["fecha"],
            zona_id=fila["zona_id"],
            responsable_id=fila["responsable_id"],
            descripcion=fila["descripcion"],
        )
