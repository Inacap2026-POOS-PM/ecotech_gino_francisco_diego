"""
Consumo de indicadores económicos desde mindicador.cl (API pública,
no necesita llave). Se usa para calcular el pago de un empleado en la
moneda del país donde se ejecuta el proyecto.

Ejemplo de respuesta de https://mindicador.cl/api/dolar:
{
    "codigo": "dolar",
    "nombre": "Dólar observado",
    "unidad_medida": "Pesos",
    "serie": [{"fecha": "2026-12-03T03:00:00.000Z", "valor": 945.3}, ...]
}
"""

import requests

from apis.errores import ErrorServicioExterno, mensaje_segun_codigo
from infraestructura.registro import log

URL_BASE = "https://mindicador.cl/api"
TIEMPO_ESPERA = 10  # segundos: si la API no responde, no se queda colgado

# Monedas que el sistema acepta -> nombre del indicador en mindicador.cl
MONEDAS = {
    "USD": "dolar",
    "EUR": "euro",
}


def obtener_tipo_cambio(moneda):
    """Devuelve el valor más reciente de la moneda en pesos chilenos.

    Retorna un diccionario con: moneda, nombre, valor (CLP) y fecha.
    """
    indicador = MONEDAS[moneda]
    try:
        respuesta = requests.get(f"{URL_BASE}/{indicador}", timeout=TIEMPO_ESPERA)
    except requests.Timeout as e:
        log.warning("mindicador.cl no respondió a tiempo")
        raise ErrorServicioExterno("El servicio de indicadores tardó demasiado. Intenta más tarde") from e
    except requests.RequestException as e:
        log.warning("Sin conexión con mindicador.cl: %s", type(e).__name__)
        raise ErrorServicioExterno("No se pudo conectar con el servicio de indicadores. Revisa tu internet") from e

    if respuesta.status_code != 200:
        log.warning("mindicador.cl respondió con código %s", respuesta.status_code)
        raise ErrorServicioExterno(mensaje_segun_codigo(respuesta.status_code, "de indicadores"))

    try:
        datos = respuesta.json()
        ultimo = datos["serie"][0]  # la serie viene ordenada: el primero es el más reciente
        valor = float(ultimo["valor"])
        fecha = ultimo["fecha"][:10]  # "2026-12-03T03:00:00.000Z" -> "2026-12-03"
    except (ValueError, KeyError, IndexError, TypeError) as e:
        log.warning("Respuesta inesperada de mindicador.cl: %s", type(e).__name__)
        raise ErrorServicioExterno("La respuesta del servicio de indicadores no tiene el formato esperado") from e

    if valor <= 0:
        raise ErrorServicioExterno("El servicio de indicadores entregó un valor inválido")

    return {"moneda": moneda, "nombre": datos.get("nombre", indicador), "valor": valor, "fecha": fecha}


def calcular_pago(sueldo_clp, valor_moneda):
    """Convierte un sueldo en pesos chilenos a la moneda extranjera."""
    return round(sueldo_clp / valor_moneda, 2)
