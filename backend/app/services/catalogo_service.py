from app.exceptions import ErrorNoEncontrado
from app.models.especie import Especie
from app.models.zona import Zona
from app.repositories.especie_repository import EspecieRepository
from app.repositories.zona_repository import ZonaRepository
from app.utils.validaciones import Validador


class CatalogoService:
    """Manejo de especies y zonas de siembra."""

    def __init__(self, especies: EspecieRepository, zonas: ZonaRepository):
        self._especies = especies
        self._zonas = zonas

    def crear_especie(
        self,
        nombre_comun: str,
        nombre_cientifico: str | None = None,
        descripcion: str | None = None,
        altura_maxima_m: float | None = None,
    ) -> Especie:
        especie = Especie(
            nombre_comun=Validador.texto_obligatorio(nombre_comun, "nombre común", 100),
            nombre_cientifico=Validador.texto_opcional(nombre_cientifico),
            descripcion=Validador.texto_opcional(descripcion),
            altura_maxima_m=Validador.positivo_opcional(
                altura_maxima_m, "altura máxima"
            ),
        )
        return self._especies.insertar(especie)

    def listar_especies(self) -> list[Especie]:
        return self._especies.listar()

    def crear_zona(
        self,
        nombre: str,
        municipio: str,
        latitud: float | None = None,
        longitud: float | None = None,
        descripcion: str | None = None,
    ) -> Zona:
        Validador.coordenadas(latitud, longitud)
        zona = Zona(
            nombre=Validador.texto_obligatorio(nombre, "nombre", 100),
            municipio=Validador.texto_obligatorio(municipio, "municipio", 100),
            latitud=latitud,
            longitud=longitud,
            descripcion=Validador.texto_opcional(descripcion),
        )
        return self._zonas.insertar(zona)

    def listar_zonas(self) -> list[Zona]:
        return self._zonas.listar()

    def obtener_zona(self, zona_id: int) -> Zona:
        zona = self._zonas.obtener_por_id(zona_id)
        if zona is None:
            raise ErrorNoEncontrado(f"No existe la zona {zona_id}.")
        return zona
