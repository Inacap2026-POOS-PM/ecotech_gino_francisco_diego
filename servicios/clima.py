"""
En esta pestaña se conecta la API del clima para obtener información acerca de
la temperatura, estado del tiempo y humedad
"""

import os
import requests
from servicios.diccionario import CIUDADES_CL, CONDICIONES_CLIMATICAS, validacion_ciudad
from datetime import datetime, date, timedelta
from dotenv import load_dotenv

load_dotenv()

def validacion_fecha(fecha_in: date) -> bool:
    fecha_actual = date.today()
    fecha_limite = fecha_actual + timedelta(days=12)
    if fecha_in > fecha_limite or fecha_in < fecha_actual:
        print("Fecha indicada fuera de límites, por favor intente de nuevo")
        return False
    return True

def formato_fecha() -> str:
    while True:
        fecha = input("Indica la fecha formato DD-MM-AAAA que deseas buscar: ")
        try:
            fecha_transformar = datetime.strptime(fecha, "%d-%m-%Y").date()
            if validacion_fecha(fecha_transformar):
                fecha_validada = fecha_transformar.strftime("%Y-%m-%d")
                return fecha_validada
        except:
            print("Formato o fecha inválida, por favor intente de nuevo ej: 02-12-2026")
        

def clima_api():
    api_key = os.getenv("VC_KEY")
    if not api_key:
        print("Error: falta VC_KEY en el archivo .env")
        return

    headers = {"Authorization": f"Bearer {api_key}"}
    
    ciudad = validacion_ciudad()

    url = f'https://weather.visualcrossing.com/VisualCrossingWebServices/rest/services/timeline/{ciudad},CL'

    parametros = {"unitGroup": "metric", "key": api_key}

    try:
        respuesta = requests.get(url, params=parametros, timeout=10)
        respuesta.raise_for_status()
        climas = respuesta.json()

    except requests.exceptions.Timeout:
        print("la consulta demoró demasiado. Intente más tarde")
        return

    except requests.exceptions.HTTPError:
        print("Error HTTP, revise credenciales o código")
        return

    except requests.exceptions.RequestException:
        print("No es posible conectarse al servidor")
        return


    if respuesta.status_code == 200:
        fecha_busqueda = formato_fecha()


    for clima in climas["days"]:
        if clima["datetime"] == fecha_busqueda:
            condicion_climatica = CONDICIONES_CLIMATICAS.get(clima["conditions"])
            print(f"La temperatura en {ciudad}, es de {clima["temp"]}°C. Humedad: {clima["humidity"]}%. Condición climática: {condicion_climatica}")

#resultado = clima_api()



