"""Validaciones de los datos que escribe el usuario."""

import re
from datetime import date

from app.exceptions import ErrorValidacion


class Validador:
    """Métodos para validar datos.

    Si el dato es válido lo devuelven limpio; si no, lanzan
    ErrorValidacion con un mensaje para mostrar en la app.
    """

    PATRON_CORREO = re.compile(r"^[\w.+-]+@[\w-]+(\.[\w-]+)+$")

    @staticmethod
    def texto_obligatorio(valor: str | None, campo: str, maximo: int = 150) -> str:
        limpio = (valor or "").strip()
        if not limpio:
            raise ErrorValidacion(f"El campo '{campo}' es obligatorio.")
        if len(limpio) > maximo:
            raise ErrorValidacion(
                f"El campo '{campo}' no puede pasar de {maximo} caracteres."
            )
        return limpio

    @staticmethod
    def texto_opcional(valor: str | None) -> str | None:
        """Quita espacios. Un texto vacío se guarda como None (NULL)."""
        limpio = (valor or "").strip()
        return limpio or None

    @staticmethod
    def correo(valor: str | None) -> str:
        correo = Validador.texto_obligatorio(valor, "correo").lower()
        if not Validador.PATRON_CORREO.match(correo):
            raise ErrorValidacion("El correo no tiene un formato válido.")
        return correo

    @staticmethod
    def contrasena(valor: str | None) -> str:
        contrasena = valor or ""
        if len(contrasena) < 8:
            raise ErrorValidacion("La contraseña debe tener al menos 8 caracteres.")
        if not re.search(r"[A-Za-z]", contrasena) or not re.search(r"\d", contrasena):
            raise ErrorValidacion("La contraseña debe tener letras y números.")
        return contrasena

    @staticmethod
    def coordenadas(latitud: float | None, longitud: float | None) -> None:
        if (latitud is None) != (longitud is None):
            raise ErrorValidacion("Debe indicar latitud y longitud juntas.")
        if latitud is not None and not -90 <= latitud <= 90:
            raise ErrorValidacion("La latitud debe estar entre -90 y 90.")
        if longitud is not None and not -180 <= longitud <= 180:
            raise ErrorValidacion("La longitud debe estar entre -180 y 180.")

    @staticmethod
    def positivo_opcional(valor: float | None, campo: str) -> float | None:
        if valor is not None and valor <= 0:
            raise ErrorValidacion(f"El campo '{campo}' debe ser mayor que cero.")
        return valor

    @staticmethod
    def fecha_no_futura(valor: date, campo: str) -> date:
        if valor > date.today():
            raise ErrorValidacion(f"La {campo} no puede ser una fecha futura.")
        return valor
