"""Repositorios falsos en memoria para probar los servicios sin MySQL.

Imitan la interfaz pública de los repositorios reales (mismos nombres de
métodos), pero guardan los datos en un diccionario.
"""

from __future__ import annotations

import copy
from datetime import date

from app.models import Arbol, EstadoArbol, Jornada, Seguimiento, Usuario


class RepositorioEnMemoria:
    """CRUD genérico en memoria."""

    def __init__(self) -> None:
        self.datos: dict[int, object] = {}
        self._siguiente_id = 1

    def insertar(self, entidad):
        entidad.id = self._siguiente_id
        self._siguiente_id += 1
        self.datos[entidad.id] = copy.deepcopy(entidad)
        return entidad

    def actualizar(self, entidad) -> bool:
        if entidad.id not in self.datos:
            return False
        self.datos[entidad.id] = copy.deepcopy(entidad)
        return True

    def obtener_por_id(self, id_entidad: int):
        entidad = self.datos.get(id_entidad)
        return copy.deepcopy(entidad) if entidad else None

    def listar(self, limite: int = 100, desplazamiento: int = 0) -> list:
        return list(self.datos.values())[desplazamiento : desplazamiento + limite]

    def eliminar(self, id_entidad: int) -> bool:
        return self.datos.pop(id_entidad, None) is not None


class UsuarioRepositoryFalso(RepositorioEnMemoria):
    def buscar_por_correo(self, correo: str) -> Usuario | None:
        return next((u for u in self.datos.values() if u.correo == correo), None)


class EspecieRepositoryFalso(RepositorioEnMemoria):
    def buscar_por_nombre(self, texto: str) -> list:
        texto = texto.lower()
        return [e for e in self.datos.values() if texto in e.nombre_comun.lower()]


class ZonaRepositoryFalso(RepositorioEnMemoria):
    pass


class JornadaRepositoryFalso(RepositorioEnMemoria):
    def listar_desde(self, fecha: date) -> list[Jornada]:
        return sorted((j for j in self.datos.values() if j.fecha >= fecha), key=lambda j: j.fecha)


class ArbolRepositoryFalso(RepositorioEnMemoria):
    def listar_por_zona(self, zona_id: int) -> list[Arbol]:
        return [a for a in self.datos.values() if a.zona_id == zona_id]

    def listar_por_jornada(self, jornada_id: int) -> list[Arbol]:
        return [a for a in self.datos.values() if a.jornada_id == jornada_id]

    def actualizar_estado(self, arbol_id: int, estado: EstadoArbol) -> bool:
        if arbol_id not in self.datos:
            return False
        self.datos[arbol_id].estado = estado
        return True

    def contar_por_estado(self) -> dict[EstadoArbol, int]:
        conteo = dict.fromkeys(EstadoArbol, 0)
        for arbol in self.datos.values():
            conteo[arbol.estado] += 1
        return conteo


class SeguimientoRepositoryFalso(RepositorioEnMemoria):
    def __init__(self, arboles: ArbolRepositoryFalso) -> None:
        super().__init__()
        self._arboles = arboles

    def registrar_y_actualizar_arbol(self, seguimiento: Seguimiento) -> Seguimiento:
        self.insertar(seguimiento)
        self._arboles.actualizar_estado(seguimiento.arbol_id, seguimiento.estado)
        return seguimiento

    def listar_por_arbol(self, arbol_id: int) -> list[Seguimiento]:
        return [s for s in self.datos.values() if s.arbol_id == arbol_id]
