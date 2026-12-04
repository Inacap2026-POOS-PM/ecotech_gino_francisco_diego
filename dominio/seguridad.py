import bcrypt
from dominio.excepciones import DatoInvalidoError


def validar_contrasena(contrasena: str) -> None:
    if not isinstance(contrasena, str) or len(contrasena) < 8:
        raise DatoInvalidoError("La contraseña debe tener al menos 8 caracteres")
    if len(contrasena.encode("utf-8")) > 72:
        raise DatoInvalidoError("La contraseña no puede superar los 72 bytes")


def hash_contrasena(contrasena_plana: str) -> str:
    sal = bcrypt.gensalt(rounds=12)
    return bcrypt.hashpw(contrasena_plana.encode("utf-8"), sal).decode("utf-8")


def verificar_contrasena(intento: str, hash_almacenado: str) -> bool:
    try:
        return bcrypt.checkpw(intento.encode("utf-8"), hash_almacenado.encode("utf-8"))
    except ValueError:
        return False