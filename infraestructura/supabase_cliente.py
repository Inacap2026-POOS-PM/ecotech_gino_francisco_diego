import os
from contextlib import contextmanager
from functools import lru_cache

import httpx
from dotenv import load_dotenv
from postgrest.exceptions import APIError
from supabase import create_client

from infraestructura.conexion import ErrorDeConexion, ErrorDeIntegridad
from infraestructura.registro import log

load_dotenv()

# Códigos de PostgreSQL para restricciones: not null, llave foránea, única y check
CODIGOS_INTEGRIDAD = {"23502", "23503", "23505", "23514"}


@lru_cache(maxsize=1)
def obtener_cliente():
    url = os.environ.get("SUPABASE_URL")
    key = os.environ.get("SUPABASE_KEY")
    if not url or not key:
        raise ErrorDeConexion("Faltan SUPABASE_URL o SUPABASE_KEY en el .env")
    return create_client(url, key)


@contextmanager
def operacion_supabase():
    try:
        yield obtener_cliente()
    except APIError as e:
        log.warning("Supabase rechazó la operación: código %s, %s", e.code, e.message)
        if str(e.code) == "23505":
            raise ErrorDeIntegridad("Ya existe un registro con ese dato") from e
        if str(e.code) == "23503":
            raise ErrorDeIntegridad("No se puede completar: hay registros relacionados") from e
        if str(e.code) in CODIGOS_INTEGRIDAD:
            raise ErrorDeIntegridad("Falta un dato obligatorio o un dato no es válido") from e
        raise ErrorDeConexion("La base de datos rechazó la operación") from e
    except httpx.HTTPError as e:
        # Se registra solo el tipo de error: el texto completo puede incluir la URL del proyecto
        log.error("No se pudo conectar con Supabase: %s", type(e).__name__)
        raise ErrorDeConexion("No se pudo conectar con la base de datos. Revisa tu conexión a internet e intenta más tarde") from e
