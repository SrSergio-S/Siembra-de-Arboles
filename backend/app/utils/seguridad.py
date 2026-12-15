"""Seguridad: cifrado de contraseñas y tokens de sesión."""

import hashlib
import hmac
import secrets
from datetime import UTC, datetime, timedelta

import jwt

from app.exceptions import ErrorAutenticacion


class GestorContrasenas:
    """Cifra y verifica contraseñas con PBKDF2-SHA256.

    En la base de datos se guarda:  algoritmo$iteraciones$sal$hash
    La "sal" es aleatoria, así dos usuarios con la misma contraseña
    tienen hashes distintos.
    """

    ALGORITMO = "pbkdf2_sha256"

    def __init__(self, iteraciones: int = 600_000):
        self._iteraciones = iteraciones

    def hashear(self, contrasena: str) -> str:
        sal = secrets.token_bytes(16)
        resumen = self._calcular(contrasena, sal, self._iteraciones)
        return f"{self.ALGORITMO}${self._iteraciones}${sal.hex()}${resumen.hex()}"

    def verificar(self, contrasena: str, hash_guardado: str) -> bool:
        try:
            algoritmo, iteraciones, sal_hex, resumen_hex = hash_guardado.split("$")
        except ValueError:
            return False
        if algoritmo != self.ALGORITMO:
            return False
        calculado = self._calcular(contrasena, bytes.fromhex(sal_hex), int(iteraciones))
        # compare_digest evita ataques que miden el tiempo de comparación.
        return hmac.compare_digest(calculado.hex(), resumen_hex)

    @staticmethod
    def _calcular(contrasena: str, sal: bytes, iteraciones: int) -> bytes:
        return hashlib.pbkdf2_hmac(
            "sha256", contrasena.encode("utf-8"), sal, iteraciones
        )


class GestorTokens:
    """Crea y valida los tokens de sesión (JWT).

    Al iniciar sesión, la app recibe un token firmado con la clave secreta
    y lo envía en cada petición. Nadie puede falsificarlo sin la clave.
    """

    DIAS_VALIDEZ = 7

    def __init__(self, clave_secreta: str):
        self._clave = clave_secreta

    def crear(self, usuario_id: int) -> str:
        vence = datetime.now(UTC) + timedelta(days=self.DIAS_VALIDEZ)
        return jwt.encode(
            {"sub": str(usuario_id), "exp": vence}, self._clave, algorithm="HS256"
        )

    def leer_usuario_id(self, token: str) -> int:
        try:
            datos = jwt.decode(token, self._clave, algorithms=["HS256"])
            return int(datos["sub"])
        except jwt.ExpiredSignatureError as error:
            raise ErrorAutenticacion(
                "La sesión venció. Inicie sesión de nuevo."
            ) from error
        except (jwt.InvalidTokenError, KeyError, ValueError) as error:
            raise ErrorAutenticacion(
                "Sesión no válida. Inicie sesión de nuevo."
            ) from error
