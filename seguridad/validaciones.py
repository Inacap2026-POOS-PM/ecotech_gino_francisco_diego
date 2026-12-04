"""
Validación de las entradas del usuario antes de usarlas.

Se usa una "lista blanca": se define qué caracteres SÍ se permiten y se
rechaza todo lo demás. Es más seguro que intentar adivinar qué
caracteres peligrosos bloquear.
"""

import re

from dominio.excepciones import DatoInvalidoError

# Usuario: letras sin tilde, números, punto o guion bajo; 3 a 20 caracteres
PATRON_USUARIO = re.compile(r"[A-Za-z0-9._]{3,20}")

# Ciudad: letras (con tildes y ñ), espacios, guion y apóstrofo; 2 a 50 caracteres.
# Evita que se envíen a la API símbolos como & ? / # = que podrían alterar la consulta.
PATRON_CIUDAD = re.compile(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ' -]{2,50}")

LARGO_MINIMO_CONTRASENA = 8
LARGO_MAXIMO_CONTRASENA = 64


def validar_usuario(nombre):
    nombre = (nombre or "").strip()
    if not nombre:
        raise DatoInvalidoError("El usuario no puede estar vacío")
    if not PATRON_USUARIO.fullmatch(nombre):
        raise DatoInvalidoError(
            "El usuario debe tener de 3 a 20 caracteres: letras, números, punto o guion bajo"
        )
    return nombre.lower()


def validar_contrasena_nueva(contrasena):
    """Reglas para crear una contraseña (al iniciar sesión solo se exige que no esté vacía)."""
    if not contrasena:
        raise DatoInvalidoError("La contraseña no puede estar vacía")
    if len(contrasena) < LARGO_MINIMO_CONTRASENA:
        raise DatoInvalidoError(f"La contraseña debe tener al menos {LARGO_MINIMO_CONTRASENA} caracteres")
    if len(contrasena) > LARGO_MAXIMO_CONTRASENA:
        raise DatoInvalidoError(f"La contraseña no puede superar {LARGO_MAXIMO_CONTRASENA} caracteres")
    if not re.search(r"[A-Za-z]", contrasena) or not re.search(r"\d", contrasena):
        raise DatoInvalidoError("La contraseña debe tener al menos una letra y un número")
    return contrasena


def validar_ciudad(ciudad):
    ciudad = " ".join((ciudad or "").split())  # quita espacios repetidos
    if not ciudad:
        raise DatoInvalidoError("La ciudad no puede estar vacía")
    if not PATRON_CIUDAD.fullmatch(ciudad):
        raise DatoInvalidoError("La ciudad solo puede tener letras, espacios y guiones (2 a 50 caracteres)")
    return ciudad


def validar_moneda(moneda, permitidas):
    moneda = (moneda or "").strip().upper()
    if moneda not in permitidas:
        raise DatoInvalidoError(f"Moneda no disponible. Opciones: {', '.join(permitidas)}")
    return moneda
