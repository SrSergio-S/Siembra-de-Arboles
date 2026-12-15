from app.models.arbol import Arbol
from app.models.enums import EstadoArbol
from app.repositories.repositorio_base import RepositorioBase


class ArbolRepository(RepositorioBase):
    """Consultas de la tabla arboles."""

    def insertar(self, arbol: Arbol) -> Arbol:
        arbol.id = self._conexion.ejecutar(
            "INSERT INTO arboles (especie_id, zona_id, jornada_id, sembrado_por, fecha_siembra, "
            "latitud, longitud, estado, notas) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)",
            (
                arbol.especie_id,
                arbol.zona_id,
                arbol.jornada_id,
                arbol.sembrado_por,
                arbol.fecha_siembra,
                arbol.latitud,
                arbol.longitud,
                arbol.estado.value,
                arbol.notas,
            ),
        )
        return arbol

    def obtener_por_id(self, arbol_id: int) -> Arbol | None:
        return self._buscar_uno("SELECT * FROM arboles WHERE id = %s", (arbol_id,))

    def listar_por_zona(self, zona_id: int) -> list[Arbol]:
        """Árboles de una zona, los más recientes primero."""
        return self._buscar_varios(
            "SELECT * FROM arboles WHERE zona_id = %s ORDER BY fecha_siembra DESC, id DESC",
            (zona_id,),
        )

    def contar_por_estado(self) -> dict[EstadoArbol, int]:
        """Cuántos árboles hay en cada estado (incluye los que tienen 0)."""
        filas = self._conexion.consultar(
            "SELECT estado, COUNT(*) AS total FROM arboles GROUP BY estado"
        )
        conteo = {estado: 0 for estado in EstadoArbol}
        for fila in filas:
            conteo[EstadoArbol(fila["estado"])] = fila["total"]
        return conteo

    def _a_modelo(self, fila: dict) -> Arbol:
        return Arbol(
            id=fila["id"],
            especie_id=fila["especie_id"],
            zona_id=fila["zona_id"],
            jornada_id=fila["jornada_id"],
            sembrado_por=fila["sembrado_por"],
            fecha_siembra=fila["fecha_siembra"],
            latitud=self._a_float(fila["latitud"]),
            longitud=self._a_float(fila["longitud"]),
            estado=EstadoArbol(fila["estado"]),
            notas=fila["notas"],
        )
