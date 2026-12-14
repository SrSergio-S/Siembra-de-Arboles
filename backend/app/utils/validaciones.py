"""Validaciones reutilizables de los datos que ingresa el usuario."""

from __future__ import annotations

import re
from datetime import date

from app.exceptions import ErrorValidacion


class Validador:
    """Métodos estáticos de validación.

    Todos lanzan ``ErrorValidacion`` con un mensaje listo para mostrarse
    en pantalla cuando el dato no es válido, y devuelven el dato limpio
    cuando sí lo es.
    """

    _PATRON_CORREO = re.compile(r"^[\w.+-]+@[\w-]+(\.[\w-]+)+$")
    LONGITUD_MINIMA_CONTRASENA = 8

    @staticmethod
    def texto_obligatorio(valor: str | None, campo: str, maximo: int = 150) -> str:
        """Verifica que el texto no esté vacío ni supere ``maximo`` caracteres."""
        limpio = (valor or "").strip()
        if not limpio:
            raise ErrorValidacion(f"El campo '{campo}' es obligatorio.")
        if len(limpio) > maximo:
            raise ErrorValidacion(f"El campo '{campo}' no puede superar {maximo} caracteres.")
        return limpio

    @staticmethod
    def texto_opcional(valor: str | None) -> str | None:
        """Quita espacios; convierte el texto vacío en ``None``."""
        limpio = (valor or "").strip()
        return limpio or None

    @classmethod
    def correo(cls, valor: str | None) -> str:
        """Valida el formato del correo y lo devuelve en minúsculas."""
        correo = cls.texto_obligatorio(valor, "correo").lower()
        if not cls._PATRON_CORREO.match(correo):
            raise ErrorValidacion("El correo electrónico no tiene un formato válido.")
        return correo

    @classmethod
    def contrasena(cls, valor: str | None) -> str:
        """Exige una longitud mínima y al menos una letra y un número."""
        contrasena = valor or ""
        if len(contrasena) < cls.LONGITUD_MINIMA_CONTRASENA:
            raise ErrorValidacion(
                f"La contraseña debe tener al menos {cls.LONGITUD_MINIMA_CONTRASENA} caracteres."
            )
        if not (re.search(r"[A-Za-z]", contrasena) and re.search(r"\d", contrasena)):
            raise ErrorValidacion("La contraseña debe tener letras y números.")
        return contrasena

    @staticmethod
    def coordenadas(latitud: float | None, longitud: float | None) -> None:
        """Ambas coordenadas deben venir juntas y dentro de rango."""
        if (latitud is None) != (longitud is None):
            raise ErrorValidacion("Debe indicar latitud y longitud juntas.")
        if latitud is not None and not -90 <= latitud <= 90:
            raise ErrorValidacion("La latitud debe estar entre -90 y 90.")
        if longitud is not None and not -180 <= longitud <= 180:
            raise ErrorValidacion("La longitud debe estar entre -180 y 180.")

    @staticmethod
    def positivo_opcional(valor: float | None, campo: str) -> float | None:
        """Si hay valor, debe ser mayor que cero."""
        if valor is not None and valor <= 0:
            raise ErrorValidacion(f"El campo '{campo}' debe ser mayor que cero.")
        return valor

    @staticmethod
    def fecha_no_futura(valor: date, campo: str) -> date:
        """La fecha no puede ser posterior a hoy."""
        if valor > date.today():
            raise ErrorValidacion(f"La {campo} no puede ser una fecha futura.")
        return valor
