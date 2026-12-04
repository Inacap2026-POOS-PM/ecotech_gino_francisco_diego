"""
Protección de contraseñas con hash PBKDF2-SHA256 y sal aleatoria.

Por qué hash y no "encriptar" con una llave:
- Un hash es de una sola vía: a partir de él no se puede recuperar la
  contraseña, ni siquiera el propio sistema. Para iniciar sesión basta
  con calcular el hash de lo que escribe el usuario y compararlo.
- Si se encriptara con una llave, quien robe la llave podría
  desencriptar todas las contraseñas.
- La sal (16 bytes aleatorios por usuario) hace que dos usuarios con la
  misma contraseña tengan hashes distintos y evita las tablas precalculadas.
- Las 200.000 iteraciones hacen que probar contraseñas por fuerza bruta
  sea lento.

Formato guardado:  pbkdf2_sha256$<iteraciones>$<sal en hex>$<hash en hex>
"""

import hashlib
import hmac
import os

ALGORITMO = "pbkdf2_sha256"
ITERACIONES = 200_000
LARGO_SAL = 16


def _calcular(contrasena, sal, iteraciones):
    return hashlib.pbkdf2_hmac("sha256", contrasena.encode("utf-8"), sal, iteraciones)


def generar_hash(contrasena):
    """Devuelve el texto que se guarda en lugar de la contraseña."""
    sal = os.urandom(LARGO_SAL)
    resultado = _calcular(contrasena, sal, ITERACIONES)
    return f"{ALGORITMO}${ITERACIONES}${sal.hex()}${resultado.hex()}"


def verificar_contrasena(contrasena, guardado):
    """True si la contraseña corresponde al hash guardado."""
    if not isinstance(contrasena, str) or not isinstance(guardado, str):
        return False
    try:
        algoritmo, iteraciones, sal_hex, hash_hex = guardado.split("$")
        if algoritmo != ALGORITMO:
            return False
        calculado = _calcular(contrasena, bytes.fromhex(sal_hex), int(iteraciones))
    except ValueError:
        return False  # hash guardado con formato dañado
    # compare_digest tarda lo mismo aunque falle en el primer carácter,
    # así no se puede adivinar el hash midiendo tiempos
    return hmac.compare_digest(calculado.hex(), hash_hex)
