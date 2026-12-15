"""Programación de jornadas de siembra."""

from __future__ import annotations

from datetime import date

from app.exceptions import ErrorNoEncontrado, ErrorPermiso, ErrorValidacion
from app.models.jornada import Jornada
from app.models.usuario import Usuario
from app.repositories.jornada_repository import JornadaRepository
from app.repositories.zona_repository import ZonaRepository
from app.utils.validaciones import Validador


class JornadaService:
    """Reglas de negocio para las jornadas de siembra."""

    def __init__(self, jornadas: JornadaRepository, zonas: ZonaRepository) -> None:
        self._jornadas = jornadas
        self._zonas = zonas

    def programar(
        self,
        nombre: str,
        fecha: date,
        zona_id: int,
        responsable: Usuario,
        descripcion: str | None = None,
    ) -> Jornada:
        """Programa una nueva jornada.

        Reglas:
            * Solo un administrador puede programar jornadas.
            * La fecha no puede estar en el pasado.
            * La zona debe existir.
        """
        if not responsable.es_admin:
            raise ErrorPermiso("Solo un administrador puede programar jornadas.")
        if fecha < date.today():
            raise ErrorValidacion("No se puede programar una jornada en el pasado.")
        if self._zonas.obtener_por_id(zona_id) is None:
            raise ErrorNoEncontrado(f"No existe la zona con id {zona_id}.")

        jornada = Jornada(
            nombre=Validador.texto_obligatorio(nombre, "nombre"),
            fecha=fecha,
            zona_id=zona_id,
            responsable_id=responsable.id,
            descripcion=Validador.texto_opcional(descripcion),
        )
        return self._jornadas.insertar(jornada)

    def listar_proximas(self) -> list[Jornada]:
        """Jornadas desde hoy en adelante."""
        return self._jornadas.listar_desde(date.today())
