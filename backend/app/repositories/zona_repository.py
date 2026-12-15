from app.models.zona import Zona
from app.repositories.repositorio_base import RepositorioBase


class ZonaRepository(RepositorioBase):
    """Consultas de la tabla zonas."""

    def insertar(self, zona: Zona) -> Zona:
        zona.id = self._conexion.ejecutar(
            "INSERT INTO zonas (nombre, municipio, latitud, longitud, descripcion) "
            "VALUES (%s, %s, %s, %s, %s)",
            (
                zona.nombre,
                zona.municipio,
                zona.latitud,
                zona.longitud,
                zona.descripcion,
            ),
        )
        return zona

    def obtener_por_id(self, zona_id: int) -> Zona | None:
        return self._buscar_uno("SELECT * FROM zonas WHERE id = %s", (zona_id,))

    def listar(self) -> list[Zona]:
        return self._buscar_varios("SELECT * FROM zonas ORDER BY nombre")

    def _a_modelo(self, fila: dict) -> Zona:
        return Zona(
            id=fila["id"],
            nombre=fila["nombre"],
            municipio=fila["municipio"],
            latitud=self._a_float(fila["latitud"]),
            longitud=self._a_float(fila["longitud"]),
            descripcion=fila["descripcion"],
        )
