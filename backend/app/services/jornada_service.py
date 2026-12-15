from datetime import date

from app.exceptions import ErrorNoEncontrado, ErrorPermiso, ErrorValidacion
from app.models.jornada import Jornada
from app.models.usuario import Usuario
from app.repositories.jornada_repository import JornadaRepository
from app.repositories.zona_repository import ZonaRepository
from app.utils.validaciones import Validador


class JornadaService:
    """Programación de jornadas de siembra."""

    def __init__(self, jornadas: JornadaRepository, zonas: ZonaRepository):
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
        """Reglas: solo un administrador programa, la fecha no puede ser
        pasada y la zona debe existir."""
        if not responsable.es_admin:
            raise ErrorPermiso("Solo un administrador puede programar jornadas.")
        if fecha < date.today():
            raise ErrorValidacion("No se puede programar una jornada en el pasado.")
        if self._zonas.obtener_por_id(zona_id) is None:
            raise ErrorNoEncontrado(f"No existe la zona {zona_id}.")

        jornada = Jornada(
            nombre=Validador.texto_obligatorio(nombre, "nombre"),
            fecha=fecha,
            zona_id=zona_id,
            responsable_id=responsable.id,
            descripcion=Validador.texto_opcional(descripcion),
        )
        return self._jornadas.insertar(jornada)

    def listar_proximas(self) -> list[Jornada]:
        return self._jornadas.listar_desde(date.today())
