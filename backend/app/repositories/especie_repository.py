from app.models.especie import Especie
from app.repositories.repositorio_base import RepositorioBase


class EspecieRepository(RepositorioBase):
    """Consultas de la tabla especies."""

    def insertar(self, especie: Especie) -> Especie:
        especie.id = self._conexion.ejecutar(
            "INSERT INTO especies (nombre_comun, nombre_cientifico, descripcion, altura_maxima_m) "
            "VALUES (%s, %s, %s, %s)",
            (
                especie.nombre_comun,
                especie.nombre_cientifico,
                especie.descripcion,
                especie.altura_maxima_m,
            ),
        )
        return especie

    def obtener_por_id(self, especie_id: int) -> Especie | None:
        return self._buscar_uno("SELECT * FROM especies WHERE id = %s", (especie_id,))

    def listar(self) -> list[Especie]:
        return self._buscar_varios("SELECT * FROM especies ORDER BY nombre_comun")

    def _a_modelo(self, fila: dict) -> Especie:
        return Especie(
            id=fila["id"],
            nombre_comun=fila["nombre_comun"],
            nombre_cientifico=fila["nombre_cientifico"],
            descripcion=fila["descripcion"],
            altura_maxima_m=self._a_float(fila["altura_maxima_m"]),
        )
