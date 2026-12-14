"""Esquemas (DTO) de entrada y salida de la API, definidos con Pydantic.

* Los esquemas de ENTRADA validan el JSON que envía la app (tipos y
  formatos básicos). Las reglas del negocio siguen en los servicios.
* Los esquemas de SALIDA controlan qué datos se devuelven; por ejemplo,
  ``UsuarioSalida`` nunca incluye el hash de la contraseña.
"""

from __future__ import annotations

from datetime import date

from pydantic import BaseModel, ConfigDict, Field

from app.models import EstadoArbol, Rol


class EsquemaSalida(BaseModel):
    """Base de las respuestas: se construyen a partir de las entidades."""

    model_config = ConfigDict(from_attributes=True)


# ----------------------------------------------------------------------
# Autenticación
# ----------------------------------------------------------------------
class RegistroEntrada(BaseModel):
    nombre: str = Field(max_length=100)
    correo: str = Field(max_length=150)
    contrasena: str = Field(max_length=128)


class LoginEntrada(BaseModel):
    correo: str
    contrasena: str


class UsuarioSalida(EsquemaSalida):
    id: int
    nombre: str
    correo: str
    rol: Rol


class SesionSalida(BaseModel):
    """Respuesta del login/registro: token + datos del usuario."""

    token: str
    usuario: UsuarioSalida


# ----------------------------------------------------------------------
# Catálogos
# ----------------------------------------------------------------------
class EspecieEntrada(BaseModel):
    nombre_comun: str = Field(max_length=100)
    nombre_cientifico: str | None = Field(default=None, max_length=150)
    descripcion: str | None = None
    altura_maxima_m: float | None = None


class EspecieSalida(EsquemaSalida):
    id: int
    nombre_comun: str
    nombre_cientifico: str | None
    descripcion: str | None
    altura_maxima_m: float | None


class ZonaEntrada(BaseModel):
    nombre: str = Field(max_length=100)
    municipio: str = Field(max_length=100)
    latitud: float | None = None
    longitud: float | None = None
    descripcion: str | None = None


class ZonaSalida(EsquemaSalida):
    id: int
    nombre: str
    municipio: str
    latitud: float | None
    longitud: float | None
    descripcion: str | None


# ----------------------------------------------------------------------
# Jornadas
# ----------------------------------------------------------------------
class JornadaEntrada(BaseModel):
    nombre: str = Field(max_length=150)
    fecha: date
    zona_id: int
    descripcion: str | None = None


class JornadaSalida(EsquemaSalida):
    id: int
    nombre: str
    fecha: date
    zona_id: int
    responsable_id: int
    descripcion: str | None


# ----------------------------------------------------------------------
# Árboles y seguimiento
# ----------------------------------------------------------------------
class ArbolEntrada(BaseModel):
    especie_id: int
    zona_id: int
    fecha_siembra: date | None = None
    jornada_id: int | None = None
    latitud: float | None = None
    longitud: float | None = None
    notas: str | None = None


class ArbolSalida(EsquemaSalida):
    id: int
    especie_id: int
    zona_id: int
    jornada_id: int | None
    sembrado_por: int
    fecha_siembra: date
    latitud: float | None
    longitud: float | None
    estado: EstadoArbol
    notas: str | None


class SeguimientoEntrada(BaseModel):
    estado: EstadoArbol
    altura_cm: float | None = None
    observaciones: str | None = None
    fecha: date | None = None


class SeguimientoSalida(EsquemaSalida):
    id: int
    arbol_id: int
    usuario_id: int
    fecha: date
    estado: EstadoArbol
    altura_cm: float | None
    observaciones: str | None


# ----------------------------------------------------------------------
# Estadísticas y errores
# ----------------------------------------------------------------------
class EstadisticasSalida(BaseModel):
    total_arboles: int
    por_estado: dict[EstadoArbol, int]
    tasa_supervivencia: float


class ErrorSalida(BaseModel):
    """Formato de todos los errores: ``{"detalle": "mensaje"}``."""

    detalle: str
