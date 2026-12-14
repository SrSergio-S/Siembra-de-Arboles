"""Cifrado (hash) y verificación de contraseñas.

Se usa PBKDF2-SHA256 de la librería estándar de Python (``hashlib``), un
algoritmo recomendado para contraseñas: es lento a propósito y usa una
"sal" aleatoria, de modo que dos usuarios con la misma contraseña tienen
hashes distintos.
"""

from __future__ import annotations

import hashlib
import hmac
import secrets


class GestorContrasenas:
    """Genera y verifica hashes de contraseñas.

    Formato guardado en la base de datos::

        pbkdf2_sha256$<iteraciones>$<sal_hex>$<hash_hex>
    """

    ALGORITMO = "pbkdf2_sha256"
    ITERACIONES_POR_DEFECTO = 600_000  # Recomendación OWASP 2023+.
    BYTES_SAL = 16

    def __init__(self, iteraciones: int = ITERACIONES_POR_DEFECTO) -> None:
        """Permite bajar las iteraciones en las pruebas para que sean rápidas."""
        self._iteraciones = iteraciones

    def hashear(self, contrasena: str) -> str:
        """Devuelve el hash de ``contrasena`` listo para guardar."""
        sal = secrets.token_bytes(self.BYTES_SAL)
        resumen = self._derivar(contrasena, sal, self._iteraciones)
        return f"{self.ALGORITMO}${self._iteraciones}${sal.hex()}${resumen.hex()}"

    def verificar(self, contrasena: str, hash_guardado: str) -> bool:
        """Comprueba si ``contrasena`` corresponde a ``hash_guardado``."""
        try:
            algoritmo, iteraciones, sal_hex, resumen_hex = hash_guardado.split("$")
        except ValueError:
            return False  # Formato inválido.
        if algoritmo != self.ALGORITMO:
            return False

        calculado = self._derivar(contrasena, bytes.fromhex(sal_hex), int(iteraciones))
        # compare_digest compara en tiempo constante (evita ataques de tiempo).
        return hmac.compare_digest(calculado.hex(), resumen_hex)

    @staticmethod
    def _derivar(contrasena: str, sal: bytes, iteraciones: int) -> bytes:
        """Aplica PBKDF2-HMAC-SHA256."""
        return hashlib.pbkdf2_hmac("sha256", contrasena.encode("utf-8"), sal, iteraciones)
