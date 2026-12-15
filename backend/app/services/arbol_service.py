from datetime import date

from app.exceptions import ErrorNoEncontrado, ErrorValidacion
from app.models.arbol import Arbol
from app.models.enums import EstadoArbol
from app.models.seguimiento import Seguimiento
from app.models.usuario import Usuario
from app.repositories.arbol_repository import ArbolRepository
from app.repositories.especie_repository import EspecieRepository
from app.repositories.jornada_repository import JornadaRepository
from app.repositories.seguimiento_repository import SeguimientoRepository
from app.repositories.zona_repository import ZonaRepository
from app.utils.validaciones import Validador


class ArbolService:
    """Siembra, seguimiento y estadísticas de los árboles."""

    def __init__(
        self,
        arboles: ArbolRepository,
        seguimientos: SeguimientoRepository,
        especies: EspecieRepository,
        zonas: ZonaRepository,
        jornadas: JornadaRepository,
    ):
        self._arboles = arboles
        self._seguimientos = seguimientos
        self._especies = especies
        self._zonas = zonas
        self._jornadas = jornadas

    def sembrar(
        self,
        usuario: Usuario,
        especie_id: int,
        zona_id: int,
        fecha_siembra: date | None = None,
        jornada_id: int | None = None,
        latitud: float | None = None,
        longitud: float | None = None,
        notas: str | None = None,
    ) -> Arbol:
        """Registra un árbol recién sembrado.

        Reglas: la especie y la zona deben existir, la fecha no puede ser
        futura y, si se indica jornada, debe ser de la misma zona.
        """
        fecha = Validador.fecha_no_futura(
            fecha_siembra or date.today(), "fecha de siembra"
        )
        Validador.coordenadas(latitud, longitud)

        if self._especies.obtener_por_id(especie_id) is None:
            raise ErrorNoEncontrado(f"No existe la especie {especie_id}.")
        if self._zonas.obtener_por_id(zona_id) is None:
            raise ErrorNoEncontrado(f"No existe la zona {zona_id}.")
        if jornada_id is not None:
            jornada = self._jornadas.obtener_por_id(jornada_id)
            if jornada is None:
                raise ErrorNoEncontrado(f"No existe la jornada {jornada_id}.")
            if jornada.zona_id != zona_id:
                raise ErrorValidacion("La jornada es de otra zona.")

        arbol = Arbol(
            especie_id=especie_id,
            zona_id=zona_id,
            sembrado_por=usuario.id,
            fecha_siembra=fecha,
            jornada_id=jornada_id,
            latitud=latitud,
            longitud=longitud,
            notas=Validador.texto_opcional(notas),
        )
        return self._arboles.insertar(arbol)

    def obtener(self, arbol_id: int) -> Arbol:
        arbol = self._arboles.obtener_por_id(arbol_id)
        if arbol is None:
            raise ErrorNoEncontrado(f"No existe el árbol {arbol_id}.")
        return arbol

    def listar_por_zona(self, zona_id: int) -> list[Arbol]:
        return self._arboles.listar_por_zona(zona_id)

    def registrar_seguimiento(
        self,
        usuario: Usuario,
        arbol_id: int,
        estado: EstadoArbol,
        altura_cm: float | None = None,
        observaciones: str | None = None,
        fecha: date | None = None,
    ) -> Seguimiento:
        """Registra una visita de control y actualiza el estado del árbol.

        Reglas: no se hace seguimiento a un árbol muerto y la fecha no
        puede ser futura ni anterior a la siembra.
        """
        arbol = self.obtener(arbol_id)
        if not arbol.esta_vivo:
            raise ErrorValidacion("No se puede hacer seguimiento a un árbol muerto.")

        fecha = Validador.fecha_no_futura(fecha or date.today(), "fecha de seguimiento")
        if fecha < arbol.fecha_siembra:
            raise ErrorValidacion("El seguimiento no puede ser anterior a la siembra.")

        seguimiento = Seguimiento(
            arbol_id=arbol_id,
            usuario_id=usuario.id,
            fecha=fecha,
            estado=estado,
            altura_cm=Validador.positivo_opcional(altura_cm, "altura"),
            observaciones=Validador.texto_opcional(observaciones),
        )
        return self._seguimientos.insertar(seguimiento)

    def historial(self, arbol_id: int) -> list[Seguimiento]:
        self.obtener(arbol_id)  # Lanza error si el árbol no existe.
        return self._seguimientos.listar_por_arbol(arbol_id)

    def resumen_por_estado(self) -> dict[EstadoArbol, int]:
        return self._arboles.contar_por_estado()

    def tasa_supervivencia(self) -> float:
        """Porcentaje de árboles vivos (de 0 a 100)."""
        resumen = self.resumen_por_estado()
        total = sum(resumen.values())
        if total == 0:
            return 0.0
        vivos = total - resumen[EstadoArbol.MUERTO]
        return round(vivos * 100 / total, 2)
