import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path

from dotenv import load_dotenv

from infraestructura.registro import log

load_dotenv()

RUTA_ESQUEMA = Path(__file__).resolve().parent.parent / "db" / "01_esquema.sql"


class ErrorDeConexion(Exception):
    pass


class ErrorDeIntegridad(ErrorDeConexion):
    """La base rechazó la operación por una restricción (clave duplicada,
    llave foránea, campo obligatorio, etc.)."""


def mensaje_integridad(detalle):
    """Traduce el error de la base a un mensaje simple, sin mostrar
    nombres de tablas ni columnas."""
    detalle = detalle.upper()
    if "UNIQUE" in detalle:
        return "Ya existe un registro con ese dato"
    if "FOREIGN KEY" in detalle:
        return "No se puede completar: hay registros relacionados"
    if "NOT NULL" in detalle or "CHECK" in detalle:
        return "Falta un dato obligatorio o un dato no es válido"
    return "La base de datos rechazó la operación"


@contextmanager
def obtener_conexion():
    # Si no hay .env, se usa un archivo local por defecto para que el
    # proyecto también corra en un computador limpio.
    ruta = os.environ.get("DB_NOMBRE", "ecotech.db")
    conn = None
    try:
        conn = sqlite3.connect(ruta)
        conn.execute("PRAGMA foreign_keys = ON")
        yield conn
        conn.commit()
    except sqlite3.IntegrityError as e:
        if conn:
            conn.rollback()
        log.warning("SQLite rechazó la operación: %s", e)  # el detalle va al log
        raise ErrorDeIntegridad(mensaje_integridad(str(e))) from e
    except sqlite3.Error as e:
        if conn:
            conn.rollback()
        log.error("Error de SQLite: %s", e)
        raise ErrorDeConexion("No se pudo operar sobre la base de datos") from e
    finally:
        if conn:
            conn.close()


def inicializar_bd():
    """Crea las tablas de SQLite si todavía no existen (es seguro repetirla,
    porque el esquema usa CREATE TABLE IF NOT EXISTS)."""
    try:
        sql = RUTA_ESQUEMA.read_text(encoding="utf-8")
    except OSError as e:
        log.error("No se pudo leer el esquema %s: %s", RUTA_ESQUEMA, e)
        raise ErrorDeConexion("No se pudo preparar la base de datos") from e
    with obtener_conexion() as conn:
        conn.executescript(sql)
