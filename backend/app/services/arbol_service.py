"""Siembra y seguimiento de árboles."""

from __future__ import annotations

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
    """Reglas de negocio del registro y seguimiento de árboles."""

    def __init__(
        self,
        arboles: ArbolRepository,
        seguimientos: SeguimientoRepository,
        especies: EspecieRepository,
        zonas: ZonaRepository,
        jornadas: JornadaRepository,
    ) -> None:
        self._arboles = arboles
        self._seguimientos = seguimientos
        self._especies = especies
        self._zonas = zonas
        self._jornadas = jornadas

    # ------------------------------------------------------------------
    # Siembra
    # ------------------------------------------------------------------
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

        Reglas:
            * La especie y la zona deben existir.
            * Si se indica jornada, debe existir y ser de la misma zona.
            * La fecha de siembra no puede ser futura (por defecto, hoy).
            * Las coordenadas deben ser válidas.
        """
        fecha = Validador.fecha_no_futura(fecha_siembra or date.today(), "fecha de siembra")
        Validador.coordenadas(latitud, longitud)
        self._verificar_existe(self._especies.obtener_por_id(especie_id), "especie", especie_id)
        self._verificar_existe(self._zonas.obtener_por_id(zona_id), "zona", zona_id)

        if jornada_id is not None:
            jornada = self._jornadas.obtener_por_id(jornada_id)
            self._verificar_existe(jornada, "jornada", jornada_id)
            if jornada.zona_id != zona_id:
                raise ErrorValidacion("La jornada indicada pertenece a otra zona.")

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
        """Devuelve un árbol o lanza ``ErrorNoEncontrado``."""
        arbol = self._arboles.obtener_por_id(arbol_id)
        self._verificar_existe(arbol, "árbol", arbol_id)
        return arbol

    def listar_por_zona(self, zona_id: int) -> list[Arbol]:
        """Árboles de una zona."""
        return self._arboles.listar_por_zona(zona_id)

    def listar_por_jornada(self, jornada_id: int) -> list[Arbol]:
        """Árboles sembrados durante una jornada."""
        self._verificar_existe(self._jornadas.obtener_por_id(jornada_id), "jornada", jornada_id)
        return self._arboles.listar_por_jornada(jornada_id)

    # ------------------------------------------------------------------
    # Seguimiento
    # ------------------------------------------------------------------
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

        Reglas:
            * El árbol debe existir y no puede estar marcado como muerto.
            * La fecha no puede ser futura ni anterior a la siembra.
            * La altura, si se indica, debe ser positiva.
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
        return self._seguimientos.registrar_y_actualizar_arbol(seguimiento)

    def historial(self, arbol_id: int) -> list[Seguimiento]:
        """Seguimientos de un árbol, del más reciente al más antiguo."""
        self.obtener(arbol_id)  # Valida que exista.
        return self._seguimientos.listar_por_arbol(arbol_id)

    # ------------------------------------------------------------------
    # Estadísticas
    # ------------------------------------------------------------------
    def resumen_por_estado(self) -> dict[EstadoArbol, int]:
        """Cantidad de árboles en cada estado."""
        return self._arboles.contar_por_estado()

    def tasa_supervivencia(self) -> float:
        """Porcentaje de árboles vivos sobre el total sembrado (0 a 100)."""
        resumen = self.resumen_por_estado()
        total = sum(resumen.values())
        if total == 0:
            return 0.0
        vivos = total - resumen[EstadoArbol.MUERTO]
        return round(vivos * 100 / total, 2)

    # ------------------------------------------------------------------
    # Auxiliares
    # ------------------------------------------------------------------
    @staticmethod
    def _verificar_existe(entidad: object | None, nombre: str, id_entidad: int) -> None:
        """Lanza ``ErrorNoEncontrado`` si ``entidad`` es ``None``."""
        if entidad is None:
            raise ErrorNoEncontrado(f"No existe el/la {nombre} con id {id_entidad}.")
