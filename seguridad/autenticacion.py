"""
Registro de usuarios del sistema e inicio de sesión.

Los usuarios se guardan localmente en un archivo JSON (por defecto
usuarios.json, configurable con USUARIOS_ARCHIVO en .env). El archivo
solo contiene el nombre de usuario, el rol y el HASH de la contraseña:
nunca la contraseña real. Además está en .gitignore y se crea con
permisos de lectura solo para el dueño.
"""

import json
import os
from pathlib import Path

from dotenv import load_dotenv

from dominio.excepciones import DatoInvalidoError, EcoTechError
from seguridad.contrasenas import generar_hash, verificar_contrasena
from seguridad.validaciones import validar_contrasena_nueva, validar_usuario

load_dotenv()

ROLES = ("Administrador", "Empleado")

# Hash de una contraseña cualquiera. Si el usuario no existe se verifica
# contra este hash igual, para que la respuesta tarde lo mismo que con un
# usuario real y no se pueda descubrir qué usuarios existen.
_HASH_FALSO = generar_hash("usuario-inexistente-123")


class ErrorDeAutenticacion(EcoTechError):
    """Problema con el archivo de usuarios."""


class RepositorioUsuarios:

    def __init__(self, ruta=None):
        self.ruta = Path(ruta or os.getenv("USUARIOS_ARCHIVO", "usuarios.json"))

    def _leer(self):
        if not self.ruta.exists():
            return {}
        try:
            with self.ruta.open(encoding="utf-8") as archivo:
                datos = json.load(archivo)
        except (OSError, json.JSONDecodeError) as e:
            raise ErrorDeAutenticacion("No se pudo leer el archivo de usuarios") from e
        if not isinstance(datos, dict):
            raise ErrorDeAutenticacion("El archivo de usuarios está dañado")
        return datos

    def _escribir(self, usuarios):
        temporal = self.ruta.with_suffix(".tmp")
        try:
            with temporal.open("w", encoding="utf-8") as archivo:
                json.dump(usuarios, archivo, indent=2, ensure_ascii=False)
            os.chmod(temporal, 0o600)  # solo el dueño puede leerlo
            os.replace(temporal, self.ruta)  # reemplazo completo: nunca queda a medio escribir
        except OSError as e:
            raise ErrorDeAutenticacion("No se pudo guardar el archivo de usuarios") from e

    def hay_usuarios(self):
        return bool(self._leer())

    def crear(self, nombre, contrasena, rol="Empleado"):
        nombre = validar_usuario(nombre)
        validar_contrasena_nueva(contrasena)
        if rol not in ROLES:
            raise DatoInvalidoError(f"Rol desconocido. Opciones: {', '.join(ROLES)}")
        usuarios = self._leer()
        if nombre in usuarios:
            raise DatoInvalidoError("Ese nombre de usuario ya existe")
        usuarios[nombre] = {"rol": rol, "hash": generar_hash(contrasena)}
        self._escribir(usuarios)
        return nombre

    def autenticar(self, nombre, contrasena):
        """Devuelve el rol si las credenciales son correctas, o None si no.

        No dice si falló el usuario o la contraseña, para no ayudar a
        quien intente adivinar cuentas.
        """
        if not nombre or not contrasena:
            return None
        try:
            nombre = validar_usuario(nombre)
        except DatoInvalidoError:
            verificar_contrasena(contrasena, _HASH_FALSO)
            return None
        datos = self._leer().get(nombre)
        if datos is None:
            verificar_contrasena(contrasena, _HASH_FALSO)
            return None
        if verificar_contrasena(contrasena, datos.get("hash")):
            return datos.get("rol")
        return None
