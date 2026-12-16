from app.models.enums import EstadoArbol
from app.models.seguimiento import Seguimiento
from app.repositories.repositorio_base import RepositorioBase


class SeguimientoRepository(RepositorioBase):
    """Consultas de la tabla seguimientos."""

    def insertar(self, seguimiento: Seguimiento) -> Seguimiento:
        """Guarda el seguimiento y actualiza el estado del árbol.

        Se hace en una sola transacción: si una de las dos falla,
        no se guarda ninguna.
        """
        seguimiento.id = self._conexion.ejecutar_transaccion(
            [
                (
                    "INSERT INTO seguimientos (arbol_id, usuario_id, fecha, estado, altura_cm, "
                    "observaciones) VALUES (%s, %s, %s, %s, %s, %s)",
                    (
                        seguimiento.arbol_id,
                        seguimiento.usuario_id,
                        seguimiento.fecha,
                        seguimiento.estado.value,
                        seguimiento.altura_cm,
                        seguimiento.observaciones,
                    ),
                ),
                (
                    "UPDATE arboles SET estado = %s WHERE id = %s",
                    (seguimiento.estado.value, seguimiento.arbol_id),
                ),
            ]
        )
        return seguimiento

    def listar_por_arbol(self, arbol_id: int) -> list[Seguimiento]:
        """Historial de un árbol, el más reciente primero."""
        return self._buscar_varios(
            "SELECT * FROM seguimientos WHERE arbol_id = %s ORDER BY fecha DESC, id DESC",
            (arbol_id,),
        )

    def _a_modelo(self, fila: dict) -> Seguimiento:
        return Seguimiento(
            id=fila["id"],
            arbol_id=fila["arbol_id"],
            usuario_id=fila["usuario_id"],
            fecha=fila["fecha"],
            estado=EstadoArbol(fila["estado"]),
            altura_cm=self._a_float(fila["altura_cm"]),
            observaciones=fila["observaciones"],
        )
