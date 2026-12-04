"""
Consumo del clima actual desde OpenWeatherMap. Se usa para saber si las
condiciones en la ciudad de un proyecto permiten trabajar en terreno.

La API key se lee desde el archivo .env (variable OPENWEATHER_API_KEY),
nunca se escribe en el código.

Datos que se usan de la respuesta JSON:
    main.temp        -> temperatura en °C (por units=metric)
    main.humidity    -> humedad en %
    weather[0].id    -> código del tipo de clima (2xx tormenta, 5xx lluvia...)
    weather[0].description -> descripción en español (por lang=es)
"""

import os

import requests
from dotenv import load_dotenv

from apis.errores import ErrorServicioExterno, mensaje_segun_codigo
from infraestructura.registro import log

load_dotenv()

URL = "https://api.openweathermap.org/data/2.5/weather"
TIEMPO_ESPERA = 10  # segundos

# Límites para recomendar o no el trabajo en terreno
TEMPERATURA_MINIMA = 2
TEMPERATURA_MAXIMA = 32
HUMEDAD_MAXIMA = 90


def obtener_clima(ciudad, pais="CL"):
    """Devuelve el clima actual de la ciudad.

    Retorna un diccionario con: ciudad, temperatura, humedad, estado y codigo.
    """
    api_key = os.getenv("OPENWEATHER_API_KEY")
    if not api_key:
        raise ErrorServicioExterno("Falta configurar OPENWEATHER_API_KEY en el archivo .env")

    params = {
        "q": f"{ciudad},{pais}",
        "appid": api_key,
        "units": "metric",  # grados Celsius
        "lang": "es",       # descripción en español
    }
    try:
        respuesta = requests.get(URL, params=params, timeout=TIEMPO_ESPERA)
    except requests.Timeout as e:
        log.warning("OpenWeatherMap no respondió a tiempo")
        raise ErrorServicioExterno("El servicio del clima tardó demasiado. Intenta más tarde") from e
    except requests.RequestException as e:
        # Solo se registra el TIPO de error: el texto completo incluye la URL con la API key
        log.warning("Sin conexión con OpenWeatherMap: %s", type(e).__name__)
        raise ErrorServicioExterno("No se pudo conectar con el servicio del clima. Revisa tu internet") from e

    if respuesta.status_code != 200:
        log.warning("OpenWeatherMap respondió con código %s", respuesta.status_code)
        if respuesta.status_code == 404:
            raise ErrorServicioExterno(f"No se encontró la ciudad '{ciudad}'")
        raise ErrorServicioExterno(mensaje_segun_codigo(respuesta.status_code, "del clima"))

    try:
        datos = respuesta.json()
        return {
            "ciudad": datos["name"],
            "temperatura": float(datos["main"]["temp"]),
            "humedad": int(datos["main"]["humidity"]),
            "estado": datos["weather"][0]["description"],
            "codigo": int(datos["weather"][0]["id"]),
        }
    except (ValueError, KeyError, IndexError, TypeError) as e:
        log.warning("Respuesta inesperada de OpenWeatherMap: %s", type(e).__name__)
        raise ErrorServicioExterno("La respuesta del servicio del clima no tiene el formato esperado") from e


def evaluar_condiciones(clima):
    """Revisa el clima y devuelve la lista de advertencias para trabajar
    en terreno. Si la lista está vacía, las condiciones son favorables."""
    advertencias = []
    grupo = clima["codigo"] // 100  # 2 = tormenta, 3 = llovizna, 5 = lluvia, 6 = nieve
    if grupo == 2:
        advertencias.append("Tormenta eléctrica: suspender trabajo en terreno")
    elif grupo in (3, 5):
        advertencias.append("Lluvia: riesgo para equipos e instalaciones al aire libre")
    elif grupo == 6:
        advertencias.append("Nieve: accesos y trabajo en altura pueden verse afectados")
    if clima["temperatura"] < TEMPERATURA_MINIMA:
        advertencias.append(f"Temperatura bajo {TEMPERATURA_MINIMA} °C")
    if clima["temperatura"] > TEMPERATURA_MAXIMA:
        advertencias.append(f"Temperatura sobre {TEMPERATURA_MAXIMA} °C")
    if clima["humedad"] > HUMEDAD_MAXIMA:
        advertencias.append(f"Humedad sobre {HUMEDAD_MAXIMA} %")
    return advertencias
