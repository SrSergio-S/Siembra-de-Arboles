"""Gestión de los catálogos: especies y zonas."""

from __future__ import annotations

from app.exceptions import ErrorNoEncontrado
from app.models.especie import Especie
from app.models.zona import Zona
from app.repositories.especie_repository import EspecieRepository
from app.repositories.zona_repository import ZonaRepository
from app.utils.validaciones import Validador


class CatalogoService:
    """Reglas de negocio para especies y zonas de siembra."""

    def __init__(self, especies: EspecieRepository, zonas: ZonaRepository) -> None:
        self._especies = especies
        self._zonas = zonas

    # ------------------------------------------------------------------
    # Especies
    # ------------------------------------------------------------------
    def crear_especie(
        self,
        nombre_comun: str,
        nombre_cientifico: str | None = None,
        descripcion: str | None = None,
        altura_maxima_m: float | None = None,
    ) -> Especie:
        """Agrega una especie al catálogo.

        Raises:
            ErrorValidacion: Datos inválidos.
            ErrorDuplicado: Ya existe una especie con ese nombre común.
        """
        especie = Especie(
            nombre_comun=Validador.texto_obligatorio(nombre_comun, "nombre común", 100),
            nombre_cientifico=Validador.texto_opcional(nombre_cientifico),
            descripcion=Validador.texto_opcional(descripcion),
            altura_maxima_m=Validador.positivo_opcional(altura_maxima_m, "altura máxima"),
        )
        return self._especies.insertar(especie)

    def listar_especies(self) -> list[Especie]:
        """Todas las especies del catálogo."""
        return self._especies.listar(limite=1000)

    def buscar_especies(self, texto: str) -> list[Especie]:
        """Busca especies por nombre común o científico."""
        texto = (texto or "").strip()
        return self.listar_especies() if not texto else self._especies.buscar_por_nombre(texto)

    def obtener_especie(self, especie_id: int) -> Especie:
        """Devuelve una especie o lanza ``ErrorNoEncontrado``."""
        especie = self._especies.obtener_por_id(especie_id)
        if especie is None:
            raise ErrorNoEncontrado(f"No existe la especie con id {especie_id}.")
        return especie

    # ------------------------------------------------------------------
    # Zonas
    # ------------------------------------------------------------------
    def crear_zona(
        self,
        nombre: str,
        municipio: str,
        latitud: float | None = None,
        longitud: float | None = None,
        descripcion: str | None = None,
    ) -> Zona:
        """Registra una nueva zona de siembra."""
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
        """Todas las zonas registradas."""
        return self._zonas.listar(limite=1000)

    def obtener_zona(self, zona_id: int) -> Zona:
        """Devuelve una zona o lanza ``ErrorNoEncontrado``."""
        zona = self._zonas.obtener_por_id(zona_id)
        if zona is None:
            raise ErrorNoEncontrado(f"No existe la zona con id {zona_id}.")
        return zona
