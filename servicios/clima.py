"""
En esta pestaña se conecta la API del clima para obtener información acerca de
la temperatura, estado del tiempo y humedad
"""

import requests


ciudad = input("Indica el lugar a medir: ")

url = f'https://weather.visualcrossing.com/VisualCrossingWebServices/rest/services/timeline/{ciudad},CL?unitGroup=metric'

san_pedro = (-36.801407, -73.08804)
concepcion = (-36.82699, -73.04977)

respuesta = requests.get(url, timeout=10)


climas = respuesta.json()
fecha_busqueda = input("Indica la fecha que deseas buscar: ")






for clima in climas["days"]:
    if clima["datetime"] == fecha_busqueda:
        temperatura_actual = clima["temp"]
        humedad = clima["humidity"]
        estado_tiempo = clima["conditions"]

        print(temperatura_actual, humedad, estado_tiempo)

