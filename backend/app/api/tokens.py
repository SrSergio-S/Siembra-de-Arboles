"""Creación y verificación de tokens de sesión (JWT).

Cuando el usuario inicia sesión, la API le entrega un *token* firmado. La
app de Expo lo guarda de forma segura y lo envía en cada petición con la
cabecera ``Authorization: Bearer <token>``. Como el token está firmado con
la clave secreta, nadie puede falsificarlo ni cambiar el usuario.
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import jwt

from app.exceptions import ErrorAutenticacion


class GestorTokens:
    """Emite y valida tokens JWT firmados con HS256."""

    ALGORITMO = "HS256"

    def __init__(self, clave_secreta: str, minutos_validez: int) -> None:
        self._clave = clave_secreta
        self._validez = timedelta(minutes=minutos_validez)

    def crear(self, usuario_id: int) -> str:
        """Genera un token para ``usuario_id`` que vence según la configuración."""
        ahora = datetime.now(UTC)
        datos = {"sub": str(usuario_id), "iat": ahora, "exp": ahora + self._validez}
        return jwt.encode(datos, self._clave, algorithm=self.ALGORITMO)

    def leer_usuario_id(self, token: str) -> int:
        """Devuelve el id del usuario del token.

        Raises:
            ErrorAutenticacion: Si el token es inválido, fue alterado o venció.
        """
        try:
            datos = jwt.decode(token, self._clave, algorithms=[self.ALGORITMO])
            return int(datos["sub"])
        except jwt.ExpiredSignatureError as error:
            raise ErrorAutenticacion("La sesión venció. Inicie sesión de nuevo.") from error
        except (jwt.InvalidTokenError, KeyError, ValueError) as error:
            raise ErrorAutenticacion("La sesión no es válida. Inicie sesión de nuevo.") from error
